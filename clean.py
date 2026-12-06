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


def find_cuts(env: np.ndarray) -> list:
    """Parts of long pauses to drop, as (start, end) in seconds."""
    step = ENV / SR
    smooth = np.sqrt(np.convolve(env.astype(np.float64) ** 2, np.ones(5) / 5, "same"))
    db = _db(smooth)
    speech = speech_level(env)
    limit = max(speech - 35, min(float(np.percentile(db, 10)) + 8, speech - 22))
    quiet = np.concatenate([[False], db < limit, [False]])
    edge = np.flatnonzero(quiet[1:] != quiet[:-1])
    cuts = []
    for a, b in zip(edge[::2], edge[1::2]):
        if (b - a) * step > PAUSE_MIN:
            cuts.append((a * step + PAUSE_KEEP / 2, b * step - PAUSE_KEEP / 2))
    return cuts


def _run(args, deadline, log="error"):
    r = subprocess.run([*_FF, "-loglevel", log, *args], capture_output=True, text=True, errors="replace",
                       timeout=max(1, deadline - time.time()))
    if r.returncode:
        raise RuntimeError(r.stderr[-300:])
    return r.stderr


def _cut_to_mp3(src, af, cuts, out, deadline):
    """Cuts here and not with aselect: ffmpeg refuses an expression with hundreds of cuts."""
    dec = subprocess.Popen([*_FF, "-loglevel", "quiet", "-i", src, "-af", af, "-ac", "1", "-ar", str(SR),
                            "-f", "s16le", "pipe:1"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "quiet", "-f", "s16le", "-ar", str(SR),
                            "-ac", "1", "-i", "pipe:0", "-c:a", "libmp3lame", "-b:a", "128k", out],
                           stdin=subprocess.PIPE)
    try:
        pos = 0
        for a, b in [*cuts, (None, None)]:
            end = None if a is None else int(a * SR)
            while end is None or pos < end:  # keep up to the cut
                n = SR * 10 if end is None else min(SR * 10, end - pos)
                raw = dec.stdout.read(n * 2)
                if not raw:
                    break
                if time.time() > deadline:
                    raise TimeoutError("clean timeout")
                enc.stdin.write(raw)
                pos += len(raw) // 2
            if b is not None and pos >= end:
                pos += len(dec.stdout.read((int(b * SR) - pos) * 2)) // 2
        enc.stdin.close()
        if dec.wait() or enc.wait():
            raise RuntimeError("cutting failed")
    finally:
        for p in (dec, enc):
            if p.poll() is None:
                p.kill()
                p.wait()


def clean_file(src: str, out: str, info: dict, cut: bool, progress, timeout: int) -> dict:
    """Writes out (.mp4 keeps the picture, .mp3 is sound only). Returns seconds removed."""
    deadline = time.time() + timeout
    fd, tmp = tempfile.mkstemp(suffix=".flac")
    os.close(fd)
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

        # Bring speech to a known level, then even it out. Parts far below speech are not raised.
        pre = min(40.0, -22 - speech_level(env))
        af = f"volume={pre:.2f}dB,dynaudnorm=f=300:g=15:p=0.7:m=4:t=0.04"
        log = _run(["-i", tmp, "-af", af + ",ebur128=framelog=quiet", "-f", "null", "-"], deadline, "info")
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
        lufs = float(m[-1]) if m else -70.0
        gain = min(12.0, TARGET_LUFS - lufs) if lufs > -69 else 0.0
        af += f",volume={gain:.2f}dB,alimiter=limit=0.84:level=0:latency=1"
        progress(88)

        cuts = find_cuts(env) if cut else []
        if cuts:
            _cut_to_mp3(tmp, af, cuts, out, deadline)
        elif out.endswith(".mp3"):
            _run(["-i", tmp, "-af", af, "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "128k", out], deadline)
        else:
            base = ["-i", src, "-i", tmp, "-map", "0:v:0", "-map", "1:a:0", "-af", af, "-ar", "48000",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart"]
            copy = ["-c:v", "copy"] + (["-tag:v", "hvc1"] if info.get("vcodec") == "hevc" else [])
            if info.get("vcodec") in ("h264", "hevc"):
                _run([*base, *copy, out], deadline)
            else:  # other formats do not play everywhere inside MP4
                _run([*base, "-vf", "scale='trunc(iw/2)*2':'trunc(ih/2)*2'", "-c:v", "libx264",
                      "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", out], deadline)
        return {"cut_sec": round(float(sum(b - a for a, b in cuts)), 1)}
    finally:
        for p in (dec, enc):
            if p and p.poll() is None:
                p.kill()
                p.wait()
        os.unlink(tmp)
