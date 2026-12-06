"""No pauses: cuts the silence out of a talking video (or recording).

Cuts fall on whole frames and the same stretch leaves picture and sound, so they
stay in step however many cuts there are. Frames go through this process as raw
pictures because ffmpeg refuses filters with hundreds of cuts.
"""
import json
import os
import subprocess
import tempfile
import time
from fractions import Fraction

import numpy as np

from clean import ENV, SR, _FF, active, denoise

# style: (cut pauses longer than, kept after a word, kept before the next one), seconds
STYLES = {"natural": (0.8, 0.22, 0.18), "fast": (0.4, 0.12, 0.10)}
BLIP = 6           # sounds shorter than this many 10 ms steps are clicks, not words
MAX_OUT = 250e6    # bytes; on Cloud Run the source and the result both sit in memory
FADE = 240         # samples of fade at each cut (5 ms), so it does not click
RATES = [Fraction(24000, 1001), Fraction(24), Fraction(25), Fraction(30000, 1001), Fraction(30),
         Fraction(50), Fraction(60000, 1001), Fraction(60)]


def _runs(flag: np.ndarray):
    f = np.concatenate([[False], flag, [False]])
    edge = np.flatnonzero(f[1:] != f[:-1])
    return list(zip(edge[::2].tolist(), edge[1::2].tolist()))


def find_cuts(env: np.ndarray, steps: int, style: str, fps: Fraction) -> list:
    """Parts to drop as (start, end) frames. steps is the whole length in 10 ms steps."""
    longest, after, before = STYLES.get(style, STYLES["natural"])
    talk = active(env)
    for a, b in _runs(talk):
        if b - a < BLIP:
            talk[a:b] = False
    if not talk.any():
        return []
    talk = np.concatenate([talk, np.zeros(max(0, steps - len(talk)), bool)])
    per = float(fps) * ENV / SR  # frames in one step
    cuts = []
    for a, b in _runs(~talk):
        if (b - a) * ENV / SR <= longest:
            continue
        start = 0 if a == 0 else int(np.ceil(a * per + after * float(fps)))
        end = int(np.ceil(b * per)) if b == len(talk) else int(b * per - before * float(fps))
        if end > start:
            cuts.append((start, end))
    return cuts


def _video(src: str) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-select_streams", "V:0", "-show_streams",
                        "-show_format", src], capture_output=True, text=True, timeout=60)
    data = json.loads(r.stdout)
    v = data["streams"][0]
    w, h = int(v["width"]), int(v["height"])
    try:
        sar = Fraction((v.get("sample_aspect_ratio") or "1:1").replace(":", "/")) or Fraction(1)
    except (ValueError, ZeroDivisionError):
        sar = Fraction(1)
    w = float(w * sar)
    rot = next((int(s["rotation"]) for s in v.get("side_data_list") or [] if "rotation" in s), 0)
    if abs(rot) % 180 == 90:
        w, h = h, w
    k = min(1.0, 1920 / max(w, h))
    try:
        fps = Fraction(v.get("avg_frame_rate") or "30")
    except (ValueError, ZeroDivisionError):
        fps = Fraction(30)
    near = min(RATES, key=lambda r: abs(r - fps))
    # phones write a slightly uneven rate; odd ones (15, 48, 120) stay or go down to 60
    fps = near if abs(near - fps) / near < 0.02 else min(max(fps, Fraction(5)), Fraction(60)).limit_denominator(1001)
    size = float((data.get("format") or {}).get("size") or 0)
    dur = float((data.get("format") or {}).get("duration") or 0)
    rate = size * 8 / dur if dur else 8e6
    rate *= 1.2 if v.get("codec_name") in ("h264", "mpeg4", "mjpeg") else 1.8  # newer codecs pack tighter
    color = "setparams=range=tv"  # raw frames carry no colour tags, HDR would turn grey
    for key, opt in (("color_primaries", "color_primaries"), ("color_transfer", "color_trc"),
                     ("color_space", "colorspace")):
        if v.get(key) not in (None, "unknown", "reserved", "gbr"):
            color += f":{opt}={v[key]}"
    return {"w": max(2, round(w * k / 2) * 2), "h": max(2, round(h * k / 2) * 2), "fps": fps,
            "rate": int(min(10e6, max(1.5e6, rate))), "color": color}


def _decode(src, channels):
    # first_pts=0 keeps sound and picture in step when the sound starts later
    return subprocess.Popen([*_FF, "-loglevel", "quiet", "-i", src, "-map", "0:a:0", "-vn",
                             "-af", "aresample=async=1:first_pts=0", "-ac", str(channels), "-ar", str(SR),
                             "-f", "f32le", "pipe:1"], stdout=subprocess.PIPE)


def _stop(*procs):
    for p in procs:
        if p and p.poll() is None:
            p.kill()
            p.wait()


def _check(deadline):
    if time.time() > deadline:
        raise TimeoutError("pauses timeout")


def _loudness(src, deadline) -> np.ndarray:
    """Level of every 10 ms with the steady noise taken out, so pauses show in noisy recordings too.
    Only used to find the pauses: the sound in the result is the original."""
    dec, env, rest = _decode(src, 1), [], np.zeros(0, np.float32)

    def read(n):
        _check(deadline)
        raw = dec.stdout.read(n * 4)
        return np.frombuffer(raw[:len(raw) // 4 * 4], "<f4")

    def write(y):
        nonlocal rest
        y = np.concatenate([rest, y])
        k = len(y) // ENV
        env.append(np.sqrt((y[:k * ENV].reshape(k, ENV) ** 2).mean(1)))
        rest = y[k * ENV:]
    try:
        denoise(read, write)
        if dec.wait() or not env:
            raise RuntimeError("audio could not be decoded")
    finally:
        _stop(dec)
    return np.concatenate(env)


def _cut_sound(src, out, cuts, codec, deadline):
    """cuts are (start, end) samples."""
    dec = _decode(src, 2)
    enc = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "f32le", "-ar", str(SR),
                            "-ac", "2", "-i", "pipe:0", *codec, out], stdin=subprocess.PIPE)
    try:
        pos, at, ramp = 0, 0, np.arange(FADE, dtype=np.float32) / FADE
        while raw := dec.stdout.read(SR * 8 * 10):
            _check(deadline)
            x = np.frombuffer(raw[:len(raw) // 8 * 8], "<f4").reshape(-1, 2).copy()
            keep, end = np.ones(len(x), bool), pos + len(x)

            def fade(start, gain):
                a, b = max(start, pos), min(start + FADE, end)
                if b > a:
                    x[a - pos:b - pos] *= gain[a - start:b - start, None]
            i = at
            while i < len(cuts) and cuts[i][0] - FADE < end:
                a, b = cuts[i]
                fade(a - FADE, ramp[::-1])
                fade(b, ramp)
                keep[max(0, a - pos):max(0, b - pos)] = False
                if b + FADE <= end and i == at:
                    at += 1
                i += 1
            enc.stdin.write(x[keep].tobytes())
            pos = end
        enc.stdin.close()
        if dec.wait() or enc.wait():
            raise RuntimeError("sound could not be written")
    finally:
        _stop(dec, enc)


def _cut_picture(src, sound, out, cuts, v, total, progress, deadline):
    w, h, fps = v["w"], v["h"], f"{v['fps'].numerator}/{v['fps'].denominator}"
    size = w * h * 3 // 2
    dec = subprocess.Popen([*_FF, "-loglevel", "quiet", "-filter_threads", "1", "-threads", "2",
                            "-i", src, "-map", "0:V:0", "-an",
                            "-vf", f"fps={fps}:start_time=0,scale={w}:{h}:out_range=tv,setsar=1",
                            "-pix_fmt", "yuv420p", "-f", "rawvideo", "pipe:1"], stdout=subprocess.PIPE, bufsize=0)
    enc = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo",
                            "-pix_fmt", "yuv420p", "-s", f"{w}x{h}", "-r", fps, "-i", "pipe:0", "-i", sound,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "22", "-threads", "2", "-rc-lookahead", "10",  # little memory
                            "-maxrate", str(v["rate"]), "-bufsize", str(v["rate"] * 2), "-vf", v["color"],
                            "-c:a", "copy", "-movflags", "+faststart", out],
                           stdin=subprocess.PIPE, bufsize=0)
    try:
        buf, n, at = memoryview(bytearray(size)), 0, 0
        while True:
            got = 0
            while got < size and (k := dec.stdout.readinto(buf[got:])):
                got += k
            if got < size:
                break
            while at < len(cuts) and n >= cuts[at][1]:
                at += 1
            if at == len(cuts) or n < cuts[at][0]:
                sent = 0
                while sent < size:
                    sent += enc.stdin.write(buf[sent:])
            n += 1
            if n % 30 == 0:
                _check(deadline)
                progress(min(99, 10 + int(n / max(1, total) * 89)))
        enc.stdin.close()
        if dec.wait() or enc.wait() or not n:
            raise RuntimeError("picture could not be written")
    finally:
        _stop(dec, enc)


def cut_file(src: str, out: str, info: dict, style: str, progress, timeout: int) -> dict:
    """Writes out (.mp4 for video, .mp3 for sound). With nothing to cut it writes no file."""
    deadline = time.time() + timeout
    v = _video(src) if info["video"] else {"fps": Fraction(100)}
    env = _loudness(src, deadline)
    progress(8)
    steps = max(len(env), int(info["dur"] * SR / ENV)) if info["video"] else len(env)
    cuts = find_cuts(env, steps, style, v["fps"])
    res = {"cut_sec": round(float(sum(b - a for a, b in cuts) / v["fps"]), 1), "cuts": len(cuts)}
    if res["cut_sec"] < 0.5:
        return {"cut_sec": 0, "cuts": 0}
    if info["video"]:
        left = max(1.0, steps * ENV / SR - res["cut_sec"])
        v["rate"] = int(min(v["rate"], MAX_OUT * 8 / left - 160e3))
    samples = [(round(a * SR / v["fps"]), round(b * SR / v["fps"])) for a, b in cuts]
    if not info["video"]:
        _cut_sound(src, out, samples, ["-c:a", "libmp3lame", "-b:a", "192k"], deadline)
        return res
    fd, sound = tempfile.mkstemp(suffix=".m4a")
    os.close(fd)
    try:
        _cut_sound(src, sound, samples, ["-c:a", "aac", "-b:a", "160k"], deadline)
        progress(10)
        _cut_picture(src, sound, out, cuts, v, steps * ENV / SR * float(v["fps"]), progress, deadline)
    finally:
        os.unlink(sound)
    return res
