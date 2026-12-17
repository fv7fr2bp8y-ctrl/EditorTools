"""Clean audio: rebuilds peaks cut by a too loud recording, removes steady background
noise from speech, softens sharp "s" sounds, evens out the voice, sets a normal
loudness and can shorten long pauses. Plain signal processing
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
CLEAN_SNR, NOISY_SNR = 50, 38      # dB between voice and noise: nothing to remove / full reduction
ESS_BELOW, ESS_MAX = 9, 8          # sharp "s" louder than voice minus 9 dB is turned down, by 8 dB at most
AR, SIDE = 32, 512                 # peak repair: model order, samples looked at on each side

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


def find_ceiling(counts: np.ndarray) -> float:
    """Level where an overloaded recording was cut off, 0 when it was not.
    counts: samples per 1/1000 of full scale. Normal speech has fewer and fewer samples
    towards the top; a cut leaves a heap there (an exact one in WAV, a wider one in MP3/AAC)."""
    used = np.flatnonzero(counts)
    if not len(used):
        return 0.0
    top = used[-1] + 1
    for w in (2, 10, 25):  # width of the heap
        for b in range(top - w, max(int(top * 0.6), 4 * w), -w):
            heap, below = counts[b:b + w].sum(), counts[b - 3 * w:b].sum() / 3
            if heap >= 12 and heap > 1.6 * below + 4 * np.sqrt(below):
                return b / 1000
    return 0.0


def repair_peaks(x: np.ndarray, ceiling: float, highest: float) -> np.ndarray:
    """Rebuilds only the cut samples from the sound around them (autoregressive fit), up to highest."""
    cut = np.flatnonzero(np.abs(x) >= ceiling)
    if not len(cut):
        return x
    y = x.astype(np.float64)
    for grp in np.split(cut, np.flatnonzero(np.diff(cut) > AR) + 1):
        a, b = max(0, grp[0] - SIDE), min(len(x), grp[-1] + SIDE)
        seg, u = y[a:b].copy(), grp - a
        if len(u) > 400 or len(seg) < 4 * AR:
            continue
        runs = np.split(grp, np.flatnonzero(np.diff(grp) > 1) + 1)
        room = np.minimum(highest, ceiling * np.concatenate([np.full(len(k), 1 + 0.05 * len(k)) for k in runs]))  # short cut, low peak
        for _ in range(2):
            r = np.fft.irfft(np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 2 * len(seg))) ** 2)[:AR + 1]
            r[0] = r[0] * 1.0001 + 1e-9
            c = np.linalg.solve(r[np.abs(np.subtract.outer(np.arange(AR), np.arange(AR)))], r[1:])
            h = np.concatenate([[1.0], -c])
            q = np.correlate(h, h, "full")[AR:]            # normal equations are banded
            q = np.concatenate([q, np.zeros(len(seg))])
            known = seg.copy()
            known[u] = 0
            rhs = -np.convolve(known, np.concatenate([q[AR:0:-1], q[:AR + 1]]), "same")[u]
            new = np.linalg.solve(q[np.abs(np.subtract.outer(u, u))], rhs)
            side = np.sign(x[grp])
            seg[u] = side * np.clip(side * new, np.abs(x[grp]), room)  # a cut peak was higher, never lower
        y[grp] = seg[u]
    return y.astype(np.float32)


def noise_reduction(power: np.ndarray, noise: np.ndarray) -> float:
    """How many dB to take from the noise: none when the recording is already clean."""
    e = power[:, _VOICE].sum(1)
    snr = 10 * np.log10(np.percentile(e, 80) / (noise[_VOICE].sum() + 1e-9) + 1e-9)
    return REDUCE_DB * float(np.clip((CLEAN_SNR - snr) / (CLEAN_SNR - NOISY_SNR), 0, 1))


_f = np.fft.rfftfreq(NFFT, 1 / SR)
_VOICE = (_f > 150) & (_f < 4000)
_ESS = (_f > 5000) & (_f < 12000)
_SHELF = np.clip((_f - 4200) / 1200, 0, 1).astype(np.float32)


def soften_s(power: np.ndarray, voice: float) -> np.ndarray:
    """dB to take from the highs of each frame. Only frames that are mostly hiss and louder
    than a normal "s" next to this voice are touched."""
    hi = 10 * np.log10(power[:, _ESS].sum(1) + 1e-12)
    lo = 10 * np.log10(power[:, _VOICE].sum(1) + 1e-12)
    d = np.where(hi > lo - 6, np.clip((hi - voice + ESS_BELOW) * 0.6, 0, ESS_MAX), 0)
    return np.convolve(d, [0.25, 0.5, 0.25], "same").astype(np.float32)


class Denoiser:
    """Wiener filter with a decision-directed estimate (Ephraim-Malah)."""

    def __init__(self, soft_s):
        bins = NFFT // 2 + 1
        self.soft_s = soft_s
        self.prev = np.zeros(bins, np.float32)
        self.tail = np.zeros(NFFT, np.float32)
        self.softened = self.frames = 0
        f = _f
        self.low = np.clip((f - 40) / 40, 0, 1).astype(np.float32)  # rumble below the voice

    def run(self, spec, power, n0, n1, r0, r1, voice):
        out = np.empty(len(spec) * HOP, np.float32)
        gains = np.empty_like(power)
        prev = self.prev
        for i in range(len(spec)):
            noise = n0 + (n1 - n0) * (i / len(spec)) + 1e-12
            post = power[i] / noise
            prio = 0.97 * prev / noise + 0.03 * np.maximum(post - 1, 0)
            g = prio / (1 + prio)
            prev = g * g * power[i]
            gains[i] = np.maximum(g, 10 ** (-(r0 + (r1 - r0) * (i / len(spec))) / 20))
        self.prev = prev
        if self.soft_s and voice > -60:  # below that there is no voice at all
            d = soften_s(power * gains * gains, voice)
            gains *= 10 ** (-d[:, None] * _SHELF / 20)
            self.softened, self.frames = self.softened + int((d > 1).sum()), self.frames + len(d)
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


def denoise(read, write, soft_s=False, spare_clean=False) -> dict:
    """Noise is learned from about 30 s around each block, so it may change slowly.
    pauses.py listens through this too, so the two extras are off unless asked for."""
    d = Denoiser(soft_s)
    used = []
    gen = _blocks(read)
    before, cur, after = None, next(gen), next(gen, None)
    last = None
    skip = NFFT - HOP
    while cur is not None:
        near = [b[1] for b in (before, cur, after) if b is not None]
        near = np.concatenate(near)
        n = _noise(near)
        r = noise_reduction(near, n) if spare_clean else REDUCE_DB
        e = np.sort(near[:, _VOICE].sum(1))
        voice = 10 * np.log10(e[len(e) // 2:].mean() + 1e-12)
        n0, r0 = last or (n, r)
        y = d.run(cur[0], cur[1], n0, n, r0, r, voice)
        used.append(r)
        write(y[skip:] if skip else y)
        skip = 0
        last = n, r
        before, cur, after = cur, after, next(gen, None) if after is not None else None
    return {"noise_db": round(float(np.mean(used)), 1), "s_pct": round(100 * d.softened / max(1, d.frames), 1)}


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


def level_gain(env: np.ndarray, talk: np.ndarray, even: float = 0.9) -> np.ndarray:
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
    db = SPEECH_DB - mid + np.clip(mid - level, -15, 15) * even
    db = np.interp(np.arange(len(env)), np.flatnonzero(ok), np.minimum(db, 40))
    return (10 ** (db / 20)).astype(np.float32)


def _run(args, deadline):
    r = subprocess.run([*_FF, "-loglevel", "error", *args], capture_output=True, text=True, errors="replace",
                       timeout=max(1, deadline - time.time()))
    if r.returncode:
        raise RuntimeError(r.stderr[-300:])


def _loudness(src, af, deadline) -> float:
    r = subprocess.run([*_FF, "-nostats", "-i", src, "-af", af + ",ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace", timeout=max(1, deadline - time.time()))
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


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


def _native(src, deadline):
    """Yields the sound as it was recorded: no resampling, every channel."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels,sample_rate",
                        "-of", "default=nw=1", src], capture_output=True, text=True, timeout=60).stdout
    v = dict(line.split("=") for line in r.split())
    ch, rate = int(v["channels"]), int(v["sample_rate"])
    yield ch, rate
    p = subprocess.Popen([*_FF, "-loglevel", "quiet", "-i", src, "-map", "0:a:0", "-vn", "-af",
                          "aresample=async=1:first_pts=0", "-f", "f32le", "pipe:1"], stdout=subprocess.PIPE)
    try:
        while raw := p.stdout.read(rate * ch * 4 * 10):
            if time.time() > deadline:
                raise TimeoutError("clean timeout")
            yield np.frombuffer(raw[:len(raw) // (4 * ch) * 4 * ch], "<f4").reshape(-1, ch)
    finally:
        p.kill()
        p.wait()


def fix_overload(src: str, dst: str, deadline: float, step=lambda sec: None) -> int:
    """Writes dst (mono, quieter) with rebuilt peaks when src was recorded too loud.
    Returns how many samples were cut; 0 means there is no dst and src is fine."""
    gen = _native(src, deadline)
    ch, rate = next(gen)
    if ch > 2:
        return 0
    counts = np.zeros((ch, 2001), np.int64)
    for x in gen:
        for c in range(ch):
            counts[c] += np.bincount(np.minimum(np.abs(x[:, c]) * 1000, 2000).astype(np.int64), minlength=2001)
    ceil = [find_ceiling(c) for c in counts]
    cut = sum(int(counts[c, int(round(v * 1000)):].sum()) for c, v in enumerate(ceil) if v)
    if not cut:
        return 0
    # the more was cut, the higher the lost peaks were (measured on speech cut on purpose)
    high = [v * min(2.5, 1 + 6.5 * np.sqrt(counts[c, int(round(v * 1000)):].sum() / counts[c].sum()))
            for c, v in enumerate(ceil)]
    gen = _native(src, deadline)
    next(gen)
    enc = subprocess.Popen([*_FF, "-loglevel", "quiet", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "pipe:0",
                            "-sample_fmt", "s32", dst], stdin=subprocess.PIPE)
    try:
        # a repaired stretch needs the sound on both sides, so SIDE samples wait for the next piece
        left = np.zeros((0, ch), np.float32)
        done, sec = 0, 0.0
        for x, end in _pairs(gen):
            buf = np.concatenate([left, x])
            y = np.mean([repair_peaks(buf[:, c], ceil[c], high[c]) if ceil[c] else buf[:, c] for c in range(ch)], 0)
            stop = len(buf) if end else max(done, len(buf) - SIDE)
            enc.stdin.write((y[done:stop] / 2.5).astype("<f4").tobytes())  # room for the new peaks
            keep = max(0, stop - SIDE)
            left, done = buf[keep:], stop - keep
            sec += len(x) / rate
            step(sec)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("peak repair failed")
    finally:
        if enc.poll() is None:
            enc.kill()
            enc.wait()
    return cut


def _pairs(gen):
    """(item, is it the last one)"""
    prev = next(gen, None)
    while prev is not None:
        cur = next(gen, None)
        yield prev, cur is None
        prev = cur


def clean_file(src: str, out: str, info: dict, cut: bool, progress, timeout: int, *,
               lufs=TARGET_LUFS, peak=0.84, even=0.9) -> dict:
    """Writes out (.mp4 keeps the picture, .mp3 and .wav are sound only). Returns what was done."""
    deadline = time.time() + timeout
    fd, tmp = tempfile.mkstemp(suffix=".flac")
    os.close(fd)
    tmp2 = tmp[:-5] + "-level.flac"
    tmp0 = tmp[:-5] + "-peaks.flac"
    dec = enc = None
    try:
        try:  # an extra: a file it cannot handle, or not in time, goes on as it is
            overload = fix_overload(src, tmp0, min(deadline, time.time() + timeout * 0.3),
                                    lambda sec: info["dur"] > 0 and progress(min(30, int(sec / info["dur"] * 30))))
        except Exception as e:
            print("peak repair skipped:", e)
            overload = 0
            if os.path.exists(tmp0):
                os.unlink(tmp0)
        start = 30 if overload else 0
        # first_pts=0 keeps sound and picture in step when the sound starts later
        dec = subprocess.Popen([*_FF, "-loglevel", "quiet", "-i", tmp0 if overload else src, "-map", "0:a:0", "-vn",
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
                progress(min(80, start + int(total / SR / info["dur"] * (80 - start))))
            return x

        def write(y):
            nonlocal rest
            enc.stdin.write(y.astype("<f4").tobytes())
            y = np.concatenate([rest, y])
            k = len(y) // ENV
            env.append(np.sqrt((y[:k * ENV].reshape(k, ENV) ** 2).mean(1)))
            rest = y[k * ENV:]

        done = denoise(read, write, soft_s=True, spare_clean=True)
        enc.stdin.close()
        if enc.wait() or dec.wait() or not total:
            raise RuntimeError("audio could not be decoded")
        env = np.concatenate(env)
        if overload:
            os.unlink(tmp0)

        talk = active(env)
        cuts = find_cuts(talk) if cut else []
        loud = _level(tmp, tmp2, level_gain(env, talk, even), cuts, deadline)
        gain = min(24.0, lufs - loud) if loud > -69 else 12.0
        limit = f"alimiter=limit={peak}:level=0:latency=1"
        if loud > -69:  # the limiter takes some loudness away: give it back, within reason
            gain += float(np.clip(lufs - _loudness(tmp2, f"volume={gain:.2f}dB,{limit}", deadline), 0, 1.5))
        # limited at 4 times the rate, so peaks between the samples stay under too
        af = f"volume={gain:.2f}dB,aresample={SR * 4},{limit},aresample={SR}"
        os.truncate(tmp, 0)  # free the memory before the last step
        progress(90)

        if out.endswith(".wav"):
            _run(["-i", tmp2, "-af", af, "-ar", "48000", "-c:a", "pcm_s24le", out], deadline)
        elif out.endswith(".mp3"):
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
        return {"cut_sec": round(sum(b - a for a, b in cuts) / SR, 1), "overload": overload, **done}
    finally:
        for p in (dec, enc):
            if p and p.poll() is None:
                p.kill()
                p.wait()
        for p in (tmp, tmp2, tmp0):
            if os.path.exists(p):
                os.unlink(p)
