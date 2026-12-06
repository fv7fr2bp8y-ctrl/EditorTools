"""Clean audio: removes steady background noise from speech, evens out the voice,
sets a normal loudness and can shorten long pauses. Plain signal processing
(ffmpeg + numpy), no AI service and no cost per file.

Audio is streamed, and the temporary file is mono FLAC, because on Cloud Run
temporary files live in memory.
"""
import os
import re
import subprocess
import tempfile
import time

import numpy as np

SR = 48000
NFFT, HOP = 2048, 512
BLOCK = 940                # STFT frames in a block, about 10 s
REDUCE_DB = 20             # how far down the noise goes; more starts to sound metallic
TARGET_LUFS = -16.0
SPEECH_DB = -20.0          # level of the voice before the final loudness step
ENV = 480                  # samples in one loudness step (10 ms)
PAUSE_MIN, PAUSE_KEEP = 0.8, 0.4   # pauses longer than this many seconds become this long

_win = np.sqrt(np.hanning(NFFT + 1)[:-1]).astype(np.float32)
_FF = ["ffmpeg", "-y", "-nostdin", "-hide_banner"]


def _noise(power: np.ndarray) -> np.ndarray:
    """Noise power per frequency: what is left in each band while nobody speaks."""
    live = power[power.mean(1) > 1e-7]  # skip digital silence
    if len(live) < 20:
        return np.full(power.shape[1], 1e-10, np.float32)
    c = np.cumsum(live, 0, dtype=np.float64)
    smooth = (c[8:] - c[:-8]) / 8
    return (np.percentile(smooth, 10, axis=0) * 1.5).astype(np.float32)


class Denoiser:
    """Wiener filter with a decision-directed estimate (Ephraim-Malah)."""

    def __init__(self):
        bins = NFFT // 2 + 1
        self.floor = 10 ** (-REDUCE_DB / 20)
        self.prev = np.zeros(bins, np.float32)
        self.tail = np.zeros(NFFT, np.float32)
        f = np.fft.rfftfreq(NFFT, 1 / SR)
        self.low = np.clip((f - 40) / 40, 0, 1).astype(np.float32)  # rumble below the voice

    def run(self, spec, power, n0, n1):
        out = np.empty(len(spec) * HOP, np.float32)
        gains = np.empty_like(power)
        prev = self.prev
        for i in range(len(spec)):
            noise = n0 + (n1 - n0) * (i / len(spec)) + 1e-12
            post = power[i] / noise
            prio = 0.97 * prev / noise + 0.03 * np.maximum(post - 1, 0)
            g = prio / (1 + prio)
            prev = g * g * power[i]
            gains[i] = np.maximum(g, self.floor)
        self.prev = prev
        frames = np.fft.irfft(spec * gains * self.low, NFFT, axis=1).astype(np.float32) * _win * 0.5
        for i, fr in enumerate(frames):
            self.tail += fr
            out[i * HOP:(i + 1) * HOP] = self.tail[:HOP]
            self.tail[:-HOP] = self.tail[HOP:]
            self.tail[-HOP:] = 0
        return out


def _blocks(read):
    """Yields (spectrum, power) blocks. read(n) returns up to n samples, empty at the end."""
    pad = NFFT - HOP
    buf = np.zeros(pad, np.float32)
    ended = False
    while not ended:
        x = read(BLOCK * HOP)
        if len(x) < BLOCK * HOP:
            ended = True
            n = -(-(len(x) + pad) // HOP) * HOP
            x = np.concatenate([x, np.zeros(n - len(x), np.float32)])
        buf = np.concatenate([buf, x])
        fr = np.lib.stride_tricks.sliding_window_view(buf, NFFT)[::HOP]
        spec = np.fft.rfft(fr * _win, axis=1).astype(np.complex64)
        yield spec, spec.real ** 2 + spec.imag ** 2
        buf = buf[len(fr) * HOP:]


def denoise(read, write):
    """Noise is learned from about 30 s around each block, so it may change slowly."""
    d = Denoiser()
    gen = _blocks(read)
    before, cur, after = None, next(gen), next(gen, None)
    last = None
    skip = NFFT - HOP
    while cur is not None:
        near = [b[1] for b in (before, cur, after) if b is not None]
        n = _noise(np.concatenate(near))
        y = d.run(cur[0], cur[1], n if last is None else last, n)
        write(y[skip:] if skip else y)
        skip = 0
        last = n
        before, cur, after = cur, after, next(gen, None) if after is not None else None


def _db(x):
    return 20 * np.log10(np.maximum(x, 1e-6))


def speech_level(env: np.ndarray) -> float:
    db = _db(env)
    loud = db[db > db.max() - 30]
    return float(np.median(loud)) if len(loud) else -60.0


def active(env: np.ndarray) -> np.ndarray:
    """True for the 10 ms steps where somebody speaks."""
    db = _db(np.sqrt(np.convolve(env.astype(np.float64) ** 2, np.ones(5) / 5, "same")))
    speech = speech_level(env)
    return db >= max(speech - 35, min(float(np.percentile(db, 10)) + 8, speech - 22))


def find_cuts(talk: np.ndarray) -> list:
    """Parts of long pauses to drop, as (start, end) in samples."""
    quiet = np.concatenate([[False], ~talk, [False]])
    edge = np.flatnonzero(quiet[1:] != quiet[:-1])
    keep = int(PAUSE_KEEP / 2 * SR)
    return [(int(a) * ENV + keep, int(b) * ENV - keep) for a, b in zip(edge[::2], edge[1::2])
            if (b - a) * ENV > PAUSE_MIN * SR]


def level_gain(env: np.ndarray, talk: np.ndarray) -> np.ndarray:
    """Gain for each 10 ms step that brings speech to one level. Only speech is measured,
    so the voice does not fade next to a pause; pauses take the gain of the speech around them."""
    if not talk.any():
        return np.ones(len(env), np.float32)

    def smooth(x, n):  # two box filters, close to a bell curve
        for _ in range(2):
            c = np.concatenate([[0.0], np.cumsum(np.pad(x, (n // 2, n - n // 2 - 1)))])
            x = c[n:] - c[:-n]
        return x
    power, weight = np.where(talk, env.astype(np.float64) ** 2, 0), talk.astype(np.float64)
    n = 120  # 1.2 s twice
    w = smooth(weight, n)
    ok = w > n * 5  # at least a little speech nearby
    if not ok.any():
        ok = w >= w.max()
    level = 10 * np.log10(np.maximum(smooth(power, n)[ok] / w[ok], 1e-12))
    mid = speech_level(env)
    db = SPEECH_DB - mid + np.clip(mid - level, -15, 15) * 0.9
    db = np.interp(np.arange(len(env)), np.flatnonzero(ok), np.minimum(db, 40))
    return (10 ** (db / 20)).astype(np.float32)


def _run(args, deadline):
    r = subprocess.run([*_FF, "-loglevel", "error", *args], capture_output=True, text=True, errors="replace",
                       timeout=max(1, deadline - time.time()))
    if r.returncode:
        raise RuntimeError(r.stderr[-300:])


def _level(src, dst, gain, cuts, deadline) -> float:
    """Applies the gain and drops the cuts. Returns the loudness of the result in LUFS."""
    dec = subprocess.Popen([*_FF, "-loglevel", "quiet", "-i", src, "-f", "f32le", "pipe:1"], stdout=subprocess.PIPE)
    with tempfile.TemporaryFile() as log:
        enc = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                                "-i", "pipe:0", "-af", "volume=-12dB,ebur128=framelog=quiet", "-sample_fmt", "s32", dst],
                               stdin=subprocess.PIPE, stderr=log)
        try:
            pos, at, steps = 0, 0, (np.arange(len(gain)) + 0.5) * ENV
            while raw := dec.stdout.read(SR * 40):
                if time.time() > deadline:
                    raise TimeoutError("clean timeout")
                x = np.frombuffer(raw, "<f4")
                a, b = max(0, pos // ENV - 1), (pos + len(x)) // ENV + 2
                g = np.interp(np.arange(pos, pos + len(x)), steps[a:b], gain[a:b]) if a < len(gain) else gain[-1]
                keep = np.ones(len(x), bool)
                while at < len(cuts) and cuts[at][0] < pos + len(x):
                    keep[max(0, cuts[at][0] - pos):max(0, cuts[at][1] - pos)] = False
                    if cuts[at][1] > pos + len(x):
                        break  # goes on in the next piece
                    at += 1
                enc.stdin.write((x * g)[keep].astype("<f4").tobytes())
                pos += len(x)
            enc.stdin.close()
            if dec.wait() or enc.wait():
                raise RuntimeError("levelling failed")
        finally:
            for p in (dec, enc):
                if p.poll() is None:
                    p.kill()
                    p.wait()
        log.seek(0)
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", log.read().decode(errors="replace"))
    return float(m[-1]) if m else -70.0


def clean_file(src: str, out: str, info: dict, cut: bool, progress, timeout: int) -> dict:
    """Writes out (.mp4 keeps the picture, .mp3 is sound only). Returns seconds removed."""
    deadline = time.time() + timeout
    fd, tmp = tempfile.mkstemp(suffix=".flac")
    os.close(fd)
    tmp2 = tmp[:-5] + "-level.flac"
    dec = enc = None
    try:
        # first_pts=0 keeps sound and picture in step when the sound starts later
        dec = subprocess.Popen([*_FF, "-loglevel", "quiet", "-i", src, "-map", "0:a:0", "-vn",
                                "-af", "aresample=async=1:first_pts=0", "-ac", "1", "-ar", str(SR),
                                "-f", "f32le", "pipe:1"], stdout=subprocess.PIPE)
        enc = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "quiet", "-f", "f32le", "-ar", str(SR),
                                "-ac", "1", "-i", "pipe:0", "-sample_fmt", "s32", tmp], stdin=subprocess.PIPE)
        env, rest, total = [], np.zeros(0, np.float32), 0

        def read(n):
            nonlocal total
            if time.time() > deadline:
                raise TimeoutError("clean timeout")
            raw = dec.stdout.read(n * 4)
            x = np.frombuffer(raw[:len(raw) // 4 * 4], "<f4")
            total += len(x)
            if info["dur"] > 0:
                progress(min(80, int(total / SR / info["dur"] * 80)))
            return x

        def write(y):
            nonlocal rest
            enc.stdin.write(y.astype("<f4").tobytes())
            y = np.concatenate([rest, y])
            k = len(y) // ENV
            env.append(np.sqrt((y[:k * ENV].reshape(k, ENV) ** 2).mean(1)))
            rest = y[k * ENV:]

        denoise(read, write)
        enc.stdin.close()
        if enc.wait() or dec.wait() or not total:
            raise RuntimeError("audio could not be decoded")
        env = np.concatenate(env)

        talk = active(env)
        cuts = find_cuts(talk) if cut else []
        lufs = _level(tmp, tmp2, level_gain(env, talk), cuts, deadline)
        gain = min(24.0, TARGET_LUFS - lufs) if lufs > -69 else 12.0
        af = f"volume={gain:.2f}dB,alimiter=limit=0.84:level=0:latency=1"
        os.truncate(tmp, 0)  # free the memory before the last step
        progress(90)

        if out.endswith(".mp3"):
            _run(["-i", tmp2, "-af", af, "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "128k", out], deadline)
        else:
            base = ["-i", src, "-i", tmp2, "-map", "0:v:0", "-map", "1:a:0", "-af", af, "-ar", "48000",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart"]
            copy = ["-c:v", "copy"] + (["-tag:v", "hvc1"] if info.get("vcodec") == "hevc" else [])
            if info.get("vcodec") in ("h264", "hevc"):
                _run([*base, *copy, out], deadline)
            else:  # other formats do not play everywhere inside MP4
                _run([*base, "-vf", "scale='trunc(iw/2)*2':'trunc(ih/2)*2'", "-c:v", "libx264",
                      "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", out], deadline)
        return {"cut_sec": round(sum(b - a for a, b in cuts) / SR, 1)}
    finally:
        for p in (dec, enc):
            if p and p.poll() is None:
                p.kill()
                p.wait()
        for p in (tmp, tmp2):
            if os.path.exists(p):
                os.unlink(p)
