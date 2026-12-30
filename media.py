"""Big uploads in pieces, and videos with burned-in subtitles.

Cloud Run accepts at most 32 MB per request, so the page sends big files to
/upload in 8 MB pieces and then names the upload in /transcribe or /burn.
The service runs as a single instance, so uploads and jobs live in memory.
"""
import asyncio
import json
import os
import re
import subprocess
import tempfile
import threading
import time
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse

import clean
import pauses
import vertical

router = APIRouter()

# Set by app.py.
check_quota = lambda request, kind: None
log_event = lambda request, name, **kw: None

MAX_UPLOAD_MB = 500
MAX_CHUNK_MB = 16
UPLOAD_TTL = 3600          # seconds an unfinished or unused upload is kept
BURN_MAX_SEC = 15 * 60     # longest video we burn subtitles into
BURN_KEEP = 30 * 60        # how long a finished video can be downloaded
BURN_TIMEOUT = 20 * 60

uploads: dict[str, dict] = {}
burns: dict[str, dict] = {}
_lock = threading.Lock()
_burn_slot = threading.Semaphore(1)  # one video at a time, the rest wait


def _cleanup():
    now = time.time()
    with _lock:
        for uid, u in list(uploads.items()):
            if now - u["ts"] > UPLOAD_TTL:
                _rm(u["path"])
                del uploads[uid]
        for bid, b in list(burns.items()):
            if b.get("finished") and now - b["finished"] > BURN_KEEP:
                _rm(b.get("out"))
                del burns[bid]


def _rm(path):
    if path:
        try:
            os.unlink(path)
        except OSError:
            pass


# ---------- uploads in pieces ----------

@router.post("/upload/start")
async def upload_start(name: str = Form("file")):
    _cleanup()
    suffix = re.sub(r"[^.a-zA-Z0-9]", "", Path(name).suffix)[:8] or ".bin"
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    uid = uuid.uuid4().hex
    with _lock:
        uploads[uid] = {"path": path, "size": 0, "ts": time.time(), "name": name[:200]}
    return {"upload_id": uid}


@router.post("/upload/{uid}")
async def upload_chunk(uid: str, request: Request, offset: int = 0):
    u = uploads.get(uid)
    if not u:
        raise HTTPException(404, "Качването е изтекло. Избери файла отново.")
    if offset != u["size"]:
        return {"size": u["size"]}  # out of order or repeated piece: tell the page where we are
    body = await request.body()
    if len(body) > MAX_CHUNK_MB * 1024 * 1024:
        raise HTTPException(413, "Твърде голямо парче")
    if u["size"] + len(body) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"Файлът е по-голям от {MAX_UPLOAD_MB}MB")
    with open(u["path"], "ab") as f:
        f.write(body)
    u["size"] += len(body)
    u["ts"] = time.time()
    return {"size": u["size"]}


def take_upload(uid: str) -> str:
    """Hands the finished upload's file to the caller, who must delete it."""
    with _lock:
        u = uploads.pop(uid, None)
    if not u or not u["size"]:
        if u:
            _rm(u["path"])
        raise HTTPException(404, "Качването е изтекло. Избери файла отново.")
    return u["path"]


# ---------- video with burned-in subtitles ----------

def probe(path: str) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path],
        capture_output=True, text=True, timeout=60)
    data = json.loads(r.stdout or "{}")
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    if not video:
        raise HTTPException(400, "Във файла няма видео")
    w, h = int(video.get("width") or 0), int(video.get("height") or 0)
    rot = 0
    for sd in video.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    rot = rot or int((video.get("tags") or {}).get("rotate", 0) or 0)
    if abs(rot) % 180 == 90:
        w, h = h, w  # phones store portrait video as rotated landscape
    dur = float((data.get("format") or {}).get("duration") or video.get("duration") or 0)
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    return {"w": w, "h": h, "dur": dur, "audio": has_audio}


def _ass_time(t: float) -> str:
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _ass_text(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    return t.replace("\\", "").replace("{", "(").replace("}", ")")


def _short_cues(segs: list, max_words: int = 4) -> list:
    """Splits segments into short captions for vertical video (Reels, TikTok)."""
    cues = []
    for s in segs:
        words = s.get("words")
        if words:
            for i in range(0, len(words), max_words):
                part = words[i:i + max_words]
                cues.append((part[0]["start"], part[-1]["end"], "".join(w["word"] for w in part)))
            continue
        ws = s["text"].split()
        if not ws:
            continue
        span = max(0.01, s["end"] - s["start"])
        total = sum(len(w) + 1 for w in ws)
        t, pos = s["start"], 0
        for i in range(0, len(ws), max_words):
            part = ws[i:i + max_words]
            pos += sum(len(w) + 1 for w in part)
            end = s["start"] + span * pos / total
            cues.append((t, end, " ".join(part)))
            t = end
    return cues


def build_ass(segs: list, w: int, h: int, style: str) -> str:
    small = min(w, h)
    if style == "reels":
        size, outline, align, margin_v = round(small * 0.085), max(3, round(small * 0.009)), 2, round(h * 0.22)
        cues = _short_cues(segs)
    else:
        size, outline, align, margin_v = round(small * 0.055), max(2, round(small * 0.005)), 2, round(h * 0.06)
        cues = _short_cues(segs, max_words=9)  # at most two lines on screen
    margin_h = round(w * 0.06)
    head = (
        "[Script Info]\nScriptType: v4.00+\nWrapStyle: 0\nScaledBorderAndShadow: yes\n"
        f"PlayResX: {w}\nPlayResY: {h}\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,{outline},{max(1, outline // 2)},{align},{margin_h},{margin_h},{margin_v},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = []
    for start, end, text in cues:
        text = _ass_text(text)
        if style == "reels":
            text = text.upper()
        if text and end > start:
            lines.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Default,,0,0,0,,{text}")
    return head + "\n".join(lines) + "\n"


def run_burn(bid: str, src: str, segs: list, style: str, info: dict):
    job = burns[bid]
    work = tempfile.mkdtemp()
    out = os.path.join(work, "out.mp4")
    try:
        with _burn_slot:
            job["status"] = "working"
            w, h = info["w"], info["h"]
            scale = min(1.0, 1920 / max(w, h))  # keep at most 1080p
            ow, oh = int(w * scale) // 2 * 2, int(h * scale) // 2 * 2
            with open(os.path.join(work, "subs.ass"), "w", encoding="utf-8") as f:
                f.write(build_ass(segs, ow, oh, style))
            vf = (f"scale={ow}:{oh}," if (ow, oh) != (w, h) else "") + "ass=subs.ass"
            cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-vf", vf,
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p"]
            cmd += ["-c:a", "aac", "-b:a", "128k"] if info["audio"] else ["-an"]
            cmd += ["-movflags", "+faststart", "-progress", "pipe:1", "-nostats", out]
            p = subprocess.Popen(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            started = time.time()
            for line in p.stdout:
                if line.startswith("out_time_us=") and info["dur"] > 0:
                    try:
                        job["progress"] = min(99, int(int(line.split("=")[1]) / 1e6 / info["dur"] * 100))
                    except ValueError:
                        pass
                if time.time() - started > BURN_TIMEOUT:
                    p.kill()
            p.wait()
            if p.returncode != 0 or not os.path.exists(out):
                err = (p.stderr.read() or "")[-300:]
                raise RuntimeError(err or "ffmpeg failed")
            job.update(status="done", progress=100, out=out)
    except Exception as e:
        job.update(status="error", error="Видеото не можа да се обработи.")
        print("burn error:", e)
        _rm(out)
    finally:
        job["finished"] = time.time()
        _rm(src)
        _rm(os.path.join(work, "subs.ass"))


@router.post("/burn")
async def burn(
    request: Request,
    segments: str = Form(...),
    style: str = Form("classic"),
    name: str = Form("video"),
    upload_id: str = Form(""),
    file: UploadFile | None = File(None),
):
    _cleanup()
    try:
        raw = json.loads(segments)
        segs = [{"start": float(s["start"]), "end": float(s["end"]), "text": str(s["text"])[:500],
                 **({"words": [{"start": float(w["start"]), "end": float(w["end"]), "word": str(w["word"])[:60]}
                               for w in s["words"][:200]]} if s.get("words") else {})}
                for s in raw[:5000]]
    except (ValueError, KeyError, TypeError):
        raise HTTPException(400, "Невалидни субтитри")
    if not segs:
        raise HTTPException(400, "Няма субтитри")
    style = "reels" if style == "reels" else "classic"

    if upload_id:
        src = take_upload(upload_id)
    elif file is not None:
        fd, src = tempfile.mkstemp(suffix=Path(file.filename or "v.mp4").suffix[:8] or ".mp4")
        with os.fdopen(fd, "wb") as f:
            f.write(await file.read())
    else:
        raise HTTPException(400, "Няма видео")

    try:
        info = probe(src)
        if info["dur"] > BURN_MAX_SEC:
            raise HTTPException(400, f"Видеото е по-дълго от {BURN_MAX_SEC // 60} минути.")
        check_quota(request, "burn")
    except HTTPException:
        _rm(src)
        raise
    except Exception:
        _rm(src)
        raise HTTPException(400, "Файлът не е видео, което можем да отворим.")

    log_event(request, "burn", extra=style)
    bid = uuid.uuid4().hex
    base = re.sub(r"[^\w.-]+", "-", Path(name).stem, flags=re.UNICODE).strip("-")[:60] or "video"
    burns[bid] = {"status": "queued", "progress": 0, "name": f"{base}-subtitles.mp4"}
    threading.Thread(target=run_burn, args=(bid, src, segs, style, info), daemon=True).start()
    return {"burn_id": bid}


@router.get("/burn/{bid}")
async def burn_status(bid: str, wait: int = 0):
    """wait=N holds the answer up to N seconds. Cloud Run gives the CPU only while a
    request is open, so without it the work nearly stops between two status checks."""
    b = burns.get(bid)
    if not b:
        raise HTTPException(404, "Няма такова видео")
    until = time.monotonic() + min(max(wait, 0), 10)
    while b["status"] == "working" and time.monotonic() < until:  # waiting jobs do not hold a slot
        await asyncio.sleep(0.2)
    return {k: b.get(k) for k in ("status", "progress", "error", "size_in", "size_out", "cut_sec", "cuts")}


class BigFile(FileResponse):
    """Cloud Run refuses answers over 32 MB that state their length. Without Content-Length
    the same bytes go out in chunks, which have no limit. Small parts keep their length."""
    async def __call__(self, scope, receive, send):
        async def send_chunked(msg):
            if msg["type"] == "http.response.start":
                size = next((int(v) for k, v in msg["headers"] if k.lower() == b"content-length"), 0)
                if size > 30_000_000:
                    msg = {**msg, "headers": [(k, v) for k, v in msg["headers"] if k.lower() != b"content-length"]}
            await send(msg)
        await super().__call__(scope, receive, send_chunked)


@router.get("/burn/{bid}/file")
async def burn_file(bid: str):
    b = burns.get(bid)
    if not b or b.get("status") != "done" or not os.path.exists(b.get("out") or ""):
        raise HTTPException(404, "Видеото вече не е налично. Направи го отново.")
    return BigFile(b["out"], media_type=b.get("mime", "video/mp4"), filename=b["name"])


# ---------- simple conversions: video to MP3, compress video, clean audio, no pauses, vertical video ----------

COMPRESS = {  # level: (crf, longest side)
    "light": (26, 1920),
    "medium": (30, 1280),
    "strong": (34, 854),
}
MP3_RATES = {"128": "128k", "192": "192k", "320": "320k"}
CONVERT_MAX_SEC = 60 * 60
CLEAN_MAX_VIDEO_MB = 300  # the result is as big as the source and both sit in memory
PAUSES_MAX_SEC = 15 * 60   # the picture is encoded again, which is slow


def probe_any(path: str) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path],
        capture_output=True, text=True, timeout=60)
    data = json.loads(r.stdout or "{}")
    streams = data.get("streams", [])
    if not streams:
        raise HTTPException(400, "Файлът не се отваря")
    info = {"dur": float((data.get("format") or {}).get("duration") or 0),
            "audio": any(s.get("codec_type") == "audio" for s in streams), "w": 0, "h": 0, "video": False}
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not (s.get("disposition") or {}).get("attached_pic")), None)
    if video:
        info["video"] = True
        info["vcodec"] = video.get("codec_name")
        info["w"], info["h"] = int(video.get("width") or 0), int(video.get("height") or 0)
    return info


def run_convert(cid: str, src: str, kind: str, opt: str, info: dict):
    job = burns[cid]
    work = tempfile.mkdtemp()
    out = os.path.join(work, "out.mp3" if kind == "mp3" else "out.mp4")
    try:
        with _burn_slot:
            job["status"] = "working"
            if kind == "mp3":
                cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-vn",
                       "-c:a", "libmp3lame", "-b:a", MP3_RATES.get(opt, "192k")]
            else:
                crf, side = COMPRESS.get(opt, COMPRESS["medium"])
                vf = f"scale='if(gt(iw,ih),min({side},iw),-2)':'if(gt(iw,ih),-2,min({side},ih))'"
                cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-vf", vf,
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p"]
                cmd += ["-c:a", "aac", "-b:a", "96k"] if info["audio"] else ["-an"]
                cmd += ["-movflags", "+faststart"]
            cmd += ["-progress", "pipe:1", "-nostats", out]
            p = subprocess.Popen(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            started = time.time()
            for line in p.stdout:
                if line.startswith("out_time_us=") and info["dur"] > 0:
                    try:
                        job["progress"] = min(99, int(int(line.split("=")[1]) / 1e6 / info["dur"] * 100))
                    except ValueError:
                        pass
                if time.time() - started > BURN_TIMEOUT:
                    p.kill()
            p.wait()
            if p.returncode != 0 or not os.path.exists(out):
                raise RuntimeError((p.stderr.read() or "")[-300:] or "ffmpeg failed")
            job.update(status="done", progress=100, out=out,
                       size_in=os.path.getsize(src), size_out=os.path.getsize(out))
    except Exception as e:
        job.update(status="error", error="Файлът не можа да се обработи.")
        print("convert error:", e)
        _rm(out)
    finally:
        job["finished"] = time.time()
        _rm(src)


def run_clean(cid: str, src: str, opt: str, info: dict, ext: str):
    job = burns[cid]
    out = os.path.join(tempfile.mkdtemp(), "out" + ext)
    try:
        with _burn_slot:
            job["status"] = "working"
            res = clean.clean_file(src, out, info, opt == "cut", lambda p: job.update(progress=p), BURN_TIMEOUT)
            job.update(status="done", progress=100, out=out,
                       size_in=os.path.getsize(src), size_out=os.path.getsize(out), **res)
    except Exception as e:
        job.update(status="error", error="Файлът не можа да се обработи.")
        print("clean error:", e)
        _rm(out)
    finally:
        job["finished"] = time.time()
        _rm(src)


def run_pauses(cid: str, src: str, opt: str, info: dict, ext: str):
    job = burns[cid]
    out = os.path.join(tempfile.mkdtemp(), "out" + ext)
    try:
        with _burn_slot:
            job["status"] = "working"
            res = pauses.cut_file(src, out, info, opt, lambda p: job.update(progress=p), BURN_TIMEOUT)
            if res["cuts"]:  # otherwise there was nothing to cut and there is no file
                job.update(out=out, size_in=os.path.getsize(src), size_out=os.path.getsize(out))
            job.update(status="done", progress=100, **res)
    except Exception as e:
        job.update(status="error", error="Файлът не можа да се обработи.")
        print("pauses error:", e)
        _rm(out)
    finally:
        job["finished"] = time.time()
        _rm(src)


def run_vertical(cid: str, src: str, opt: str, info: dict, ext: str):
    job = burns[cid]
    out = os.path.join(tempfile.mkdtemp(), "out" + ext)
    try:
        with _burn_slot:
            job["status"] = "working"
            vertical.make_file(src, out, info, opt, lambda p: job.update(progress=p), BURN_TIMEOUT)
            job.update(status="done", progress=100, out=out,
                       size_in=os.path.getsize(src), size_out=os.path.getsize(out))
    except Exception as e:
        job.update(status="error", error="Файлът не можа да се обработи.")
        print("vertical error:", e)
        _rm(out)
    finally:
        job["finished"] = time.time()
        _rm(src)


@router.post("/convert")
async def convert(
    request: Request,
    kind: str = Form(...),
    option: str = Form(""),
    name: str = Form("file"),
    upload_id: str = Form(""),
    file: UploadFile | None = File(None),
):
    _cleanup()
    if kind not in ("mp3", "compress", "clean", "pauses", "vertical"):
        raise HTTPException(400, "Непознат инструмент")
    if upload_id:
        src = take_upload(upload_id)
    elif file is not None:
        fd, src = tempfile.mkstemp(suffix=Path(file.filename or "f").suffix[:8] or ".bin")
        with os.fdopen(fd, "wb") as f:
            f.write(await file.read())
    else:
        raise HTTPException(400, "Няма файл")
    try:
        info = probe_any(src)
        if kind in ("mp3", "clean", "pauses") and not info["audio"]:
            raise HTTPException(400, "Във файла няма звук")
        if kind in ("compress", "vertical") and not info["video"]:
            raise HTTPException(400, "Във файла няма видео")
        keep_video = info["video"] and (kind in ("pauses", "vertical") or kind == "clean" and option != "cut")
        if keep_video and os.path.getsize(src) > CLEAN_MAX_VIDEO_MB * 1024 * 1024:
            raise HTTPException(413, f"Видеото е по-голямо от {CLEAN_MAX_VIDEO_MB}MB")
        if kind in ("pauses", "vertical") and keep_video and info["dur"] > PAUSES_MAX_SEC:
            raise HTTPException(400, "Видеото е по-дълго от 15 минути.")
        if kind == "vertical" and vertical.is_tall(src):
            raise HTTPException(400, "Видеото вече е вертикално.")
        if info["dur"] > CONVERT_MAX_SEC:
            raise HTTPException(400, "Файлът е по-дълъг от 60 минути.")
        check_quota(request, "convert", kind)
    except HTTPException:
        _rm(src)
        raise
    except Exception:
        _rm(src)
        raise HTTPException(400, "Файлът не се отваря")

    log_event(request, "convert", extra=f"{kind}:{option}")
    cid = uuid.uuid4().hex
    base = re.sub(r"[^\w.-]+", "-", Path(name).stem, flags=re.UNICODE).strip("-")[:60] or "file"
    out_name = f"{base}.mp3" if kind == "mp3" else f"{base}-compressed.mp4"
    if kind in ("clean", "pauses", "vertical"):
        ext = ".mp4" if keep_video else ".mp3"
        run, label = {"clean": (run_clean, "clean"), "pauses": (run_pauses, "no-pauses"),
                      "vertical": (run_vertical, "vertical")}[kind]
        burns[cid] = {"status": "queued", "progress": 0, "name": f"{base}-{label}{ext}",
                      "mime": "video/mp4" if keep_video else "audio/mpeg"}
        threading.Thread(target=run, args=(cid, src, option, info, ext), daemon=True).start()
        return {"job_id": cid}
    burns[cid] = {"status": "queued", "progress": 0, "name": out_name,
                  "mime": "audio/mpeg" if kind == "mp3" else "video/mp4"}
    threading.Thread(target=run_convert, args=(cid, src, kind, option, info), daemon=True).start()
    return {"job_id": cid}
