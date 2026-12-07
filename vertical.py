"""Vertical video: makes a 9:16 video out of a wide one, for Reels, TikTok and Shorts.

option "blur" keeps the whole picture over a blurred copy of itself; "crop:NN" cuts a
9:16 piece, NN says where from: 0 is the left edge, 50 the middle, 100 the right edge.
"""
import re
import subprocess
import time

from pauses import MAX_OUT, _video

SMOOTH_SEC = 5 * 60  # longer videos go down to 30 frames a second, or they take too long


def is_tall(src: str) -> bool:
    v = _video(src)
    return v["w"] / v["h"] < 0.58  # 9:16 is 0.5625


def picture(v: dict, option: str, dur: float) -> str:
    m = re.fullmatch(r"crop:(\d{1,3})", option)
    # 1080p only when the piece we show is big enough for it
    big = v["h"] >= 1000 if m else v["w"] >= 1000
    w, h = (1080, 1920) if big else (720, 1280)
    fps = v["fps"]
    if dur > SMOOTH_SEC and fps > 31:
        fps = fps / 2 if fps > 47 else 30
    # cut or shrink first, so a 4K picture does not go through the rest at full size
    end = "out_range=tv,setsar=1,format=yuv420p"
    if m:
        at = min(100, int(m[1])) / 100
        return (f"[0:V:0]fps={fps},crop='min(iw,ih*9/16/sar)':ih:'(iw-ow)*{at}':0,"
                f"scale={w}:{h}:{end}[v]")
    k = min(w / v["w"], h / v["h"])
    fw, fh = round(v["w"] * k / 2) * 2, round(v["h"] * k / 2) * 2
    sw, sh = w // 8 // 2 * 2, h // 8 // 2 * 2  # blurred small, which is quick
    return (f"[0:V:0]fps={fps},scale={fw}:{fh}:{end},split[a][fg];"
            f"[a]scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},gblur=sigma=5,"
            f"eq=brightness=-0.08,scale={w}:{h}:flags=bilinear,setsar=1[bg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]")


def make_file(src: str, out: str, info: dict, option: str, progress, timeout: int):
    dur = info["dur"]
    rate = int(min(10e6, MAX_OUT * 8 / max(1.0, dur) - 160e3))
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
           "-filter_complex", picture(_video(src), option, dur), "-map", "[v]", "-map", "0:a:0?",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-threads", "2", "-rc-lookahead", "10",
           "-maxrate", str(rate), "-bufsize", str(rate * 2), "-c:a", "aac", "-b:a", "160k", "-ac", "2",
           "-movflags", "+faststart", "-progress", "pipe:1", "-nostats", out]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True)
    deadline = time.time() + timeout
    try:
        for line in p.stdout:
            if line.startswith("out_time_us=") and dur > 0 and line[12:].strip().isdigit():
                progress(min(99, int(int(line[12:]) / 1e4 / dur)))
            if time.time() > deadline:
                raise TimeoutError("vertical timeout")
        if p.wait():
            raise RuntimeError("video could not be written")
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
