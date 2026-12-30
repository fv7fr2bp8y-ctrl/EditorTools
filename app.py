import io
import os
import json
import wave
import base64
import struct
import asyncio
import tempfile
import threading
import subprocess
import time
import re
import sqlite3
import hashlib
from html import escape as html_escape
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI()


@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    resp.headers["Permissions-Policy"] = "microphone=(self)"
    return resp


# Data dir (/data in the container; persisted to GCS by persist.py when PERSIST_BUCKET is set)
DATA_DIR = Path(os.environ.get("DATA_DIR", str(Path(__file__).parent)))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DAILY_TRANSCRIBE_LIMIT = 3
DAILY_TTS_LIMIT = 3
# EditorTools Pro (4.99 €/month; 1.99 for those who subscribed before December 2026): fair-use daily limits per subscriber
PRO_TRANSCRIBE_LIMIT = 100
PRO_TTS_LIMIT = 100
DAILY_BURN_LIMIT = 1     # videos with burned-in subtitles per day, free
PRO_BURN_LIMIT = 20
DAILY_CONVERT_LIMIT = 3   # conversions per day, free: MP3, compress, clean audio, no pauses, vertical video
PRO_CONVERT_LIMIT = 50
DAILY_SUMMARY_LIMIT = 1   # summaries of a recording (Gemini text), free
PRO_SUMMARY_LIMIT = 20
ALL_SUMMARY_LIMIT = 200   # everybody together per day: caps the Gemini bill
DAILY_TRANSLATE_LIMIT = 3  # subtitle translations (Gemini text), free; the same cap for everybody applies
PRO_TRANSLATE_LIMIT = 100
QUOTA_LIMITS = {  # kind: (free per day, Pro per day)
    "transcribe": (DAILY_TRANSCRIBE_LIMIT, PRO_TRANSCRIBE_LIMIT),
    "tts": (DAILY_TTS_LIMIT, PRO_TTS_LIMIT),
    "burn": (DAILY_BURN_LIMIT, PRO_BURN_LIMIT),
    "convert": (DAILY_CONVERT_LIMIT, PRO_CONVERT_LIMIT),
    "summary": (DAILY_SUMMARY_LIMIT, PRO_SUMMARY_LIMIT),
    "translate": (DAILY_TRANSLATE_LIMIT, PRO_TRANSLATE_LIMIT),
}
QUOTA_FILE = DATA_DIR / "quota.json"
quota_lock = threading.Lock()

# ---------- Analytics (privacy-friendly, self-hosted) ----------
STATS_KEY = os.environ.get("STATS_KEY", "")  # secret to view /stats
ANALYTICS_DB = DATA_DIR / "analytics.db"
IP_SALT = os.environ.get("IP_SALT", "editortools-static-salt")
analytics_lock = threading.Lock()


def init_analytics():
    with sqlite3.connect(ANALYTICS_DB) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT, day TEXT, event TEXT,
            ip_hash TEXT, country TEXT, device TEXT, browser TEXT,
            ui_lang TEXT, extra TEXT
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_day ON events(day)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_event ON events(event)")
        # Where the visit came from (filled on pageviews only).
        cols = {r[1] for r in db.execute("PRAGMA table_info(events)")}
        for col in ("source", "medium", "campaign", "landing"):
            if col not in cols:
                db.execute(f"ALTER TABLE events ADD COLUMN {col} TEXT DEFAULT ''")
        # Which of our apps, how often the visitor comes back (counters kept in the browser,
        # no visitor id), how long the wait was and how much media went through.
        for col in ("app", "first_day"):
            if col not in cols:
                db.execute(f"ALTER TABLE events ADD COLUMN {col} TEXT DEFAULT ''")
        for col in ("visit_n", "secs", "amount"):
            if col not in cols:
                db.execute(f"ALTER TABLE events ADD COLUMN {col} INTEGER DEFAULT 0")
        db.execute("CREATE INDEX IF NOT EXISTS idx_visit ON events(day, ip_hash)")


# Cloud Run wipes the disk on restart: keep the data files in a GCS bucket.
import atexit
import persist
import pro
import seo
import media
import summary
import translate
from media import take_upload
PRO_DB = DATA_DIR / "pro.db"
persist.restore(QUOTA_FILE, ANALYTICS_DB, PRO_DB)
init_analytics()
pro.init(DATA_DIR)
app.include_router(pro.router)
app.include_router(seo.router)
app.include_router(media.router)
app.include_router(summary.router)
app.include_router(translate.router)
persist.start(QUOTA_FILE, ANALYTICS_DB, PRO_DB)
atexit.register(persist.sync, QUOTA_FILE, ANALYTICS_DB, PRO_DB)


def hash_ip(ip: str, day: str) -> str:
    # daily-salted hash: same visitor consistent within a day, unlinkable across days
    return hashlib.sha256(f"{IP_SALT}:{day}:{ip}".encode()).hexdigest()[:16]


def parse_ua(ua: str):
    ua = ua or ""
    ual = ua.lower()
    if "iphone" in ual or "android" in ual or "mobile" in ual:
        device = "mobile"
    elif "ipad" in ual or "tablet" in ual:
        device = "tablet"
    else:
        device = "desktop"
    if "edg/" in ual: browser = "Edge"
    elif "chrome" in ual and "chromium" not in ual: browser = "Chrome"
    elif "firefox" in ual: browser = "Firefox"
    elif "safari" in ual: browser = "Safari"
    elif "samsungbrowser" in ual: browser = "Samsung"
    else: browser = "Other"
    # TWA / Android app heuristic
    if "wv" in ual and "android" in ual: browser = "Android app"
    return device, browser


def log_event(request: Request, event: str, ui_lang: str = "", country: str = "", extra: str = "",
              source: str = "", medium: str = "", campaign: str = "", landing: str = "",
              app: str = "", first_day: str = "", visit_n: int = 0, secs: int = 0, amount: int = 0):
    try:
        ip = get_client_ip(request)
        day = date.today().isoformat()
        ts = datetime.now(timezone.utc).isoformat()
        device, browser = parse_ua(request.headers.get("user-agent", ""))
        if not country:
            country = (request.headers.get("cf-ipcountry")
                       or request.headers.get("x-vercel-ip-country") or "")
        visitor = hash_ip(ip, day)
        with analytics_lock, sqlite3.connect(ANALYTICS_DB) as db:
            if not (country and app):
                # Events logged by the server (transcribe, tts, convert...) know neither the
                # time zone nor the app: take them from what the same visitor's page sent today.
                prev = db.execute(
                    "SELECT country, app, first_day, visit_n FROM events WHERE day=? AND ip_hash=? "
                    "AND app<>'' ORDER BY id DESC LIMIT 1", (day, visitor)).fetchone()
                if prev:
                    country = country or prev[0]
                    app, first_day, visit_n = app or prev[1], first_day or prev[2], visit_n or prev[3]
            db.execute(
                "INSERT INTO events (ts,day,event,ip_hash,country,device,browser,ui_lang,extra,"
                "source,medium,campaign,landing,app,first_day,visit_n,secs,amount) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (ts, day, event, visitor, country, device, browser, ui_lang, extra[:120],
                 source, medium, campaign, landing, app, first_day, visit_n, secs, amount),
            )
    except Exception:
        pass


SEARCH = ("google", "bing", "duckduckgo", "yahoo", "yandex", "ecosia", "brave", "baidu", "qwant")
SOCIAL = {"facebook": "facebook", "fb": "facebook", "instagram": "instagram", "t.co": "x",
          "twitter": "x", "x.com": "x", "linkedin": "linkedin", "lnkd": "linkedin",
          "youtube": "youtube", "tiktok": "tiktok", "reddit": "reddit", "pinterest": "pinterest",
          "threads": "threads", "viber": "viber", "telegram": "telegram", "whatsapp": "whatsapp"}


def classify_source(ref: str, utm_source: str, utm_medium: str) -> tuple[str, str]:
    """(source, medium) of a visit: utm tags first, then the referrer's domain."""
    from urllib.parse import urlparse
    clean = lambda v: re.sub(r"[^\w.\-]+", "_", (v or "").strip().lower())[:40]
    if utm_source:
        return clean(utm_source), clean(utm_medium) or "(няма)"
    if not ref:
        return "(директно)", "(няма)"
    if ref.startswith("android-app://"):
        return "android-app", "app"
    host = (urlparse(ref).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if not host:
        return "(директно)", "(няма)"
    if host.endswith("editortools.online") or host.endswith(".run.app") or host in ("localhost", "127.0.0.1"):
        return "(вътрешно)", "(няма)"
    for name in SEARCH:
        if host == name or host.startswith(name + ".") or f".{name}." in host:
            return name, "organic"
    for key, name in SOCIAL.items():
        if host == key or host.startswith(key + ".") or f".{key}." in host or host.endswith("." + key):
            return name, "social"
    return clean(host), "referral"


def get_client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def load_quota() -> dict:
    if QUOTA_FILE.exists():
        try:
            return json.loads(QUOTA_FILE.read_text())
        except Exception:
            return {}
    return {}


def save_quota(data: dict):
    try:
        QUOTA_FILE.write_text(json.dumps(data))
    except Exception:
        pass


def check_quota(request: Request, kind: str, tool: str = ""):
    """Free users are counted per IP, Pro subscribers per subscription token.
    With `tool` the free count is kept for that tool alone, so three MP3 files
    do not use up the vertical videos. Pro keeps one shared count."""
    token = request.headers.get("x-pro-token", "")
    if pro.is_pro(token):
        check_and_increment("pro:" + token, kind, QUOTA_LIMITS[kind][1])
    else:
        check_and_increment(get_client_ip(request), f"{kind}:{tool}" if tool else kind, QUOTA_LIMITS[kind][0])


def check_and_increment(ip: str, kind: str, limit: int):
    today = date.today().isoformat()
    with quota_lock:
        data = load_quota()
        entry = data.get(ip)
        if not entry or entry.get("date") != today:
            entry = {"date": today, "transcribe": 0, "tts": 0}
        used = entry.get(kind, 0)
        if used >= limit:
            raise HTTPException(
                429,
                f"Дневният лимит от {limit} заявки е достигнат за днес. Опитай пак утре.",
            )
        entry[kind] = used + 1
        data[ip] = entry
        save_quota(data)


def give_back(who: str, kind: str):
    with quota_lock:
        data = load_quota()
        entry = data.get(who)
        if entry and entry.get("date") == date.today().isoformat() and entry.get(kind, 0) > 0:
            entry[kind] -= 1
            save_quota(data)


def refund_quota(request: Request, kind: str):
    """Undo check_quota after a failure on our side."""
    token = request.headers.get("x-pro-token", "")
    give_back("pro:" + token if pro.is_pro(token) else get_client_ip(request), kind)


def check_summary_quota(request: Request, kind: str):
    check_quota(request, kind)
    try:
        check_and_increment("all", kind, ALL_SUMMARY_LIMIT)
    except HTTPException:
        refund_quota(request, kind)
        raise HTTPException(503, "Услугата не е налична в момента, опитай утре")


GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
TTS_MODEL = "gemini-3.8-flash-lite-tts"
TTS_VOICE = "Schedar"
TTS_VOICES = {
    "Schedar", "Algenib", "Charon", "Iapetus", "Sadaltager",
    "Aoede", "Kore", "Leda", "Vindemiatrix", "Despina",
}
tts_cache: dict[str, bytes] = {}

MODELS = ["tiny", "base", "small", "medium", "large-v2", "large-v3"]
LANGUAGES = {
    "Автоматично": None,
    "Български (bg)": "bg",
    "English (en)": "en",
    "Deutsch (de)": "de",
    "Français (fr)": "fr",
    "Español (es)": "es",
    "Italiano (it)": "it",
    "Русский (ru)": "ru",
    "Português (pt)": "pt",
}

# Active transcription jobs: job_id -> {"segments": [], "done": bool, "error": str|None, "info": dict}
jobs: dict[str, dict] = {}


def fmt_time_srt(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(segments: list) -> str:
    lines = []
    for i, seg in enumerate(segments, 1):
        lines.append(str(i))
        lines.append(f"{fmt_time_srt(seg['start'])} --> {fmt_time_srt(seg['end'])}")
        lines.append(seg["text"].strip())
        lines.append("")
    return "\n".join(lines)


def to_plain(segments: list) -> str:
    return "\n".join(seg["text"].strip() for seg in segments)


# Small models stay in memory so the next file starts at once; big ones load per job.
_models: dict = {}
_models_lock = threading.Lock()
KEEP_LOADED = {"tiny", "base", "small"}


def get_model(name: str):
    from faster_whisper import WhisperModel
    if name not in KEEP_LOADED:
        return WhisperModel(name, device="cpu", compute_type="int8")
    with _models_lock:
        if name not in _models:
            _models[name] = WhisperModel(name, device="cpu", compute_type="int8")
        return _models[name]


# Warm the default model while the container starts.
threading.Thread(target=lambda: get_model("small"), daemon=True).start()

# The "try a sample" recording: free, does not use the daily limit.
SAMPLE_FILE = Path(__file__).parent / "sample" / "primer-bg.mp3"
SAMPLE_SHA = hashlib.sha256(SAMPLE_FILE.read_bytes()).hexdigest() if SAMPLE_FILE.exists() else ""
# Example texts prefilled in the text-to-speech box (same strings as in index.html).
SAMPLE_TTS_TEXTS = {
    "Здравей! Това е примерен глас от EditorTools. Изтрий този текст, постави своя и натисни бутона, за да го чуеш.",
    "Hi! This is a sample voice from EditorTools. Delete this text, paste your own and press the button to hear it.",
    "Hallo! Das ist eine Beispielstimme von EditorTools. Lösche diesen Text, füge deinen eigenen ein und drücke den Knopf, um ihn zu hören.",
    "Bonjour ! Voici une voix d’exemple d’EditorTools. Efface ce texte, colle le tien et appuie sur le bouton pour l’écouter.",
    "¡Hola! Esta es una voz de ejemplo de EditorTools. Borra este texto, pega el tuyo y pulsa el botón para escucharlo.",
    "Olá! Esta é uma voz de exemplo do EditorTools. Apague este texto, cole o seu e toque no botão para ouvir.",
}


# Finished sample transcriptions, reused so the demo is instant and costs no CPU.
sample_results: dict[tuple, dict] = {}


def has_audio(path: str) -> bool:
    import av
    try:
        with av.open(path) as c:
            return bool(c.streams.audio)
    except Exception:
        return True  # unreadable file: keep the original error


# One transcription at a time: two big models or two long files at once ran the
# 4 GB instance out of memory and every running job was lost. The rest wait in line.
_transcribe_slot = threading.Semaphore(1)
SHRINK_OVER = 8 * 1024 * 1024  # bigger files are cut down to speech-only audio first


def shrink_to_audio(path: str) -> str:
    """Keeps only a small mono speech track (about 10 MB an hour) and deletes the original.
    Files on Cloud Run sit in memory, so a 450 MB video would hold 450 MB for the whole job."""
    try:
        if os.path.getsize(path) <= SHRINK_OVER:
            return path
    except OSError:
        return path
    out = path + ".speech.ogg"
    try:
        r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", path,
                            "-vn", "-ac", "1", "-ar", "16000", "-c:a", "libopus", "-b:a", "24k", out],
                           capture_output=True, timeout=15 * 60)
        if r.returncode == 0 and os.path.getsize(out) > 0:
            os.unlink(path)
            return out
    except Exception as e:
        print("shrink failed:", e)
    try:
        os.unlink(out)
    except OSError:
        pass
    return path  # no sound or odd file: let the normal path give its error


def run_transcription(job_id: str, audio_path: str, model_name: str, language: str | None, word_ts: bool,
                      sample_key: tuple | None = None):
    try:
        audio_path = shrink_to_audio(audio_path)
        if not _transcribe_slot.acquire(blocking=False):
            jobs[job_id]["queued"] = True
            _transcribe_slot.acquire()
            jobs[job_id]["queued"] = False
    except Exception as e:
        jobs[job_id]["error"] = str(e)
        jobs[job_id]["done"] = True
        return
    try:
        model = get_model(model_name)
        segments_gen, info = model.transcribe(
            audio_path,
            language=language,
            word_timestamps=word_ts,
            vad_filter=True,
            condition_on_previous_text=True,
        )
        jobs[job_id]["info"] = {
            "language": info.language,
            "language_probability": round(info.language_probability, 3),
            "duration": round(info.duration, 1),
        }
        for seg in segments_gen:
            segment_data = {
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "text": seg.text,
            }
            if word_ts and seg.words:
                segment_data["words"] = [
                    {"start": round(w.start, 3), "end": round(w.end, 3), "word": w.word}
                    for w in seg.words
                ]
            jobs[job_id]["segments"].append(segment_data)
        if sample_key:
            sample_results[sample_key] = {"segments": list(jobs[job_id]["segments"]),
                                          "info": dict(jobs[job_id]["info"])}
    except Exception as e:
        # A video without sound gets a code; the page explains it in the visitor's language.
        jobs[job_id]["error"] = str(e) if has_audio(audio_path) else "no_audio"
    finally:
        _transcribe_slot.release()
        jobs[job_id]["done"] = True
        # clean up temp file
        try:
            os.unlink(audio_path)
        except Exception:
            pass


MAX_FILE_MB = 500

@app.post("/transcribe")
async def transcribe(
    request: Request,
    file: UploadFile | None = File(None),
    upload_id: str = Form(""),
    model: str = Form("small"),
    language: str = Form(""),
    word_timestamps: str = Form("false"),
):
    import uuid

    if upload_id:
        # Big files come in pieces through /upload (Cloud Run takes at most 32 MB per request).
        audio_path = take_upload(upload_id)
        is_sample = False
    else:
        if file is None:
            raise HTTPException(400, "Няма файл")
        content = await file.read()
        if len(content) > MAX_FILE_MB * 1024 * 1024:
            raise HTTPException(413, f"Файлът е по-голям от {MAX_FILE_MB}MB")
        is_sample = bool(SAMPLE_SHA) and hashlib.sha256(content).hexdigest() == SAMPLE_SHA
    if not is_sample:
        try:
            check_quota(request, "transcribe")
        except HTTPException:
            if upload_id:
                os.unlink(audio_path)
            raise
    log_event(request, "transcribe", ui_lang=language, extra=("sample:" if is_sample else "") + model)

    job_id = uuid.uuid4().hex
    if not upload_id:
        suffix = Path(file.filename or "audio").suffix or ".tmp"
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        tmp.write(content)
        tmp.close()
        audio_path = tmp.name

    lang = language if language else None
    if is_sample:
        lang = "bg"  # the sample recording is Bulgarian, whatever the interface language
    word_ts = word_timestamps.lower() == "true"

    sample_key = (model, word_ts) if is_sample else None  # the sample is always Bulgarian
    if sample_key and sample_key in sample_results:
        cached = sample_results[sample_key]
        os.unlink(audio_path)
        jobs[job_id] = {"segments": list(cached["segments"]), "done": True, "error": None,
                        "info": dict(cached["info"]), "finished": time.time()}
        return {"job_id": job_id}
    now = time.time()
    for jid, j in list(jobs.items()):
        if j.get("finished") and now - j["finished"] > 600:
            jobs.pop(jid, None)
    jobs[job_id] = {"segments": [], "done": False, "error": None, "info": {}}
    t = threading.Thread(
        target=run_transcription,
        args=(job_id, audio_path, model, lang, word_ts, sample_key),
        daemon=True,
    )
    t.start()
    return {"job_id": job_id}


@app.get("/stream/{job_id}")
async def stream(job_id: str, start: int = 0):
    if job_id not in jobs:
        # The server restarted and forgot the job (or it is too old): say so once,
        # so the page shows a clear message instead of reconnecting in circles.
        lost = json.dumps({"done": True, "error": "lost"})
        return StreamingResponse(iter([f"data: {lost}\n\n"]), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache"})

    # Long files: the phone may drop the connection. The page reconnects with ?start=N
    # (segments it already has), so a finished job is kept a few minutes for that.
    async def event_gen():
        sent = max(0, start)
        info_sent = False
        queued_sent = None
        quiet = 0.0
        while True:
            job = jobs.get(job_id)
            if not job:
                yield f"data: {json.dumps({'done': True, 'error': 'lost'})}\n\n"
                break

            if job.get("queued") != queued_sent and not job["done"]:
                queued_sent = bool(job.get("queued"))
                yield f"data: {json.dumps({'queued': queued_sent})}\n\n"

            if not info_sent and job.get("info"):
                # Duration first, so the page can show real progress.
                yield f"data: {json.dumps({'info': job['info']})}\n\n"
                info_sent = True

            segs = job["segments"]
            while sent < len(segs):
                yield f"data: {json.dumps({'segment': segs[sent]})}\n\n"
                sent += 1
                quiet = 0.0

            if job["done"]:
                payload = {"done": True, "info": job.get("info", {})}
                if job["error"]:
                    payload["error"] = job["error"]
                yield f"data: {json.dumps(payload)}\n\n"
                job.setdefault("finished", time.time())
                break

            await asyncio.sleep(0.3)
            quiet += 0.3
            if quiet >= 15:
                # Keep phones and proxies from closing a silent connection.
                yield ": ping\n\n"
                quiet = 0.0

    return StreamingResponse(event_gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


def pcm_to_wav(pcm: bytes, rate: int) -> bytes:
    n = len(pcm)
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + n, b"WAVE", b"fmt ",
        16, 1, 1, rate, rate * 2, 2, 16,
        b"data", n,
    )
    return header + pcm


TTS_MAX_CHARS = 5000
TTS_CHUNK_CHARS = 400
TTS_PARALLEL = 4


def tts_chunks(text: str, size: int = TTS_CHUNK_CHARS) -> list[str]:
    """Split text into pieces of up to `size` characters, at sentence ends where possible."""
    sentences = re.split(r"(?<=[.!?…])\s+|\n+", text)
    chunks, cur = [], ""
    for s in (x.strip() for x in sentences):
        if not s:
            continue
        while len(s) > size:  # one very long sentence: cut at the last space
            cut = s.rfind(" ", 0, size)
            cut = cut if cut > 0 else size
            if cur:
                chunks.append(cur)
                cur = ""
            chunks.append(s[:cut].strip())
            s = s[cut:].strip()
        if cur and len(cur) + 1 + len(s) > size:
            chunks.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        chunks.append(cur)
    return chunks or [text]


async def gemini_tts_once(text: str, voice: str) -> tuple[bytes, int] | None:
    import httpx

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{TTS_MODEL}:generateContent?key={GEMINI_API_KEY}"
    body = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(75, connect=10)) as client:
            res = await client.post(url, json=body)
    except httpx.HTTPError:
        return None
    if res.status_code != 200:
        return None
    data = res.json()
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])
    inline = parts[0].get("inlineData") if parts else None
    if not inline or not inline.get("data"):
        return None
    rate_match = re.search(r"rate=(\d+)", inline.get("mimeType", ""))
    rate = int(rate_match.group(1)) if rate_match else 24000
    pcm = base64.b64decode(inline["data"])
    if pcm[:4] == b"RIFF":  # the 3.8 models send a WAV file, the older ones bare samples
        try:
            with wave.open(io.BytesIO(pcm)) as w:
                return w.readframes(w.getnframes()), w.getframerate()
        except (wave.Error, EOFError):
            return None
    return pcm, rate


@app.post("/tts")
async def tts(request: Request, text: str = Form(...), voice: str = Form(TTS_VOICE)):
    if not GEMINI_API_KEY:
        raise HTTPException(500, "GEMINI_API_KEY не е конфигуриран на сървъра")

    text = text.strip()
    if not text:
        raise HTTPException(400, "Празен текст")
    if len(text) > TTS_MAX_CHARS:
        raise HTTPException(413, f"Текстът е над {TTS_MAX_CHARS} знака")
    if voice not in TTS_VOICES:
        voice = TTS_VOICE

    cache_key = f"{voice}:{text}"
    if cache_key in tts_cache:
        return Response(content=tts_cache[cache_key], media_type="audio/wav")

    is_sample = text in SAMPLE_TTS_TEXTS
    if not is_sample:
        check_quota(request, "tts")
    log_event(request, "tts", extra=("sample:" if is_sample else "") + voice, amount=len(text))

    # Long text takes Gemini too long in one go (and Cloudflare cuts a request at 100 s),
    # so it is voiced in sentence chunks, a few at a time, and joined with short pauses.
    async def one(chunk: str):
        # Gemini sometimes returns text instead of audio; retries keep failures rare.
        for _ in range(3):
            r = await gemini_tts_once(chunk, voice)
            if r:
                return r
        return None

    gate = asyncio.Semaphore(TTS_PARALLEL)

    async def gated(chunk: str):
        async with gate:
            return await one(chunk)

    results = await asyncio.gather(*(gated(c) for c in tts_chunks(text)))
    if not results or any(r is None for r in results):
        raise HTTPException(502, "Gemini TTS не върна аудио")

    rate = results[0][1]
    pause = b"\x00\x00" * int(rate * 0.25)
    pcm = pause.join(r[0] for r in results)
    wav = pcm_to_wav(pcm, rate)
    tts_cache[cache_key] = wav
    return Response(content=wav, media_type="audio/wav")


@app.get("/", response_class=HTMLResponse)
async def index():
    with open(Path(__file__).parent / "index.html", encoding="utf-8") as f:
        return f.read()


pro.on_event = log_event
media.log_event = log_event
media.check_quota = check_quota
summary.log_event = log_event
summary.check_quota = check_summary_quota
summary.refund_quota = refund_quota
translate.log_event = log_event
translate.check_quota = check_summary_quota
translate.refund_quota = refund_quota

TRACK_EVENTS = {"pageview", "live", "download", "copy", "read_all", "seo_cta",
                "pro_view", "pro_checkout_start", "try", "result", "slow_start", "no_speech", "tool_open", "fail", "cta",
                "start", "abandon", "away"}


def _num(value: str, top: int) -> int:
    try:
        return max(0, min(top, int(float(value))))
    except (TypeError, ValueError):
        return 0


@app.post("/track")
async def track(request: Request, event: str = Form(...), ui_lang: str = Form(""),
                country: str = Form(""), extra: str = Form(""), path: str = Form(""),
                ref: str = Form(""), utm_source: str = Form(""), utm_medium: str = Form(""),
                utm_campaign: str = Form(""), app: str = Form(""), first_day: str = Form(""),
                visit_n: str = Form(""), secs: str = Form(""), amount: str = Form("")):
    if event not in TRACK_EVENTS:
        return {"ok": True}
    landing = re.sub(r"[^\w/\-.]", "", path)[:80]
    more = dict(
        app=re.sub(r"[^\w:]", "", app)[:20],
        first_day=first_day if re.fullmatch(r"\d{4}-\d{2}-\d{2}|old", first_day) else "",
        visit_n=_num(visit_n, 9999), secs=_num(secs, 86400), amount=_num(amount, 10_000_000))
    if event == "pageview":
        source, medium = classify_source(ref[:300], utm_source, utm_medium)
        campaign = re.sub(r"[^\w.\-]+", "_", utm_campaign.strip().lower())[:60]
        log_event(request, event, ui_lang=ui_lang, country=country, extra=extra,
                  source=source, medium=medium, campaign=campaign, landing=landing or "/", **more)
    else:
        log_event(request, event, ui_lang=ui_lang, country=country, extra=extra, landing=landing, **more)
    return {"ok": True}


@app.get("/stats", response_class=HTMLResponse)
async def stats(request: Request, key: str = ""):
    if not STATS_KEY or key != STATS_KEY:
        raise HTTPException(403, "Forbidden")
    with sqlite3.connect(ANALYTICS_DB) as db:
        db.row_factory = sqlite3.Row
        def q(sql, params=()):
            return [dict(r) for r in db.execute(sql, params).fetchall()]

        totals = {r["event"]: r["n"] for r in q(
            "SELECT event, COUNT(*) n FROM events GROUP BY event")}
        total_views = totals.get("pageview", 0)
        uniq_all = q("SELECT COUNT(DISTINCT ip_hash) n FROM events WHERE event='pageview'")[0]["n"]
        today = date.today().isoformat()
        today_views = q("SELECT COUNT(*) n FROM events WHERE event='pageview' AND day=?", (today,))[0]["n"]
        today_uniq = q("SELECT COUNT(DISTINCT ip_hash) n FROM events WHERE event='pageview' AND day=?", (today,))[0]["n"]
        by_day = q("SELECT day, COUNT(*) views, COUNT(DISTINCT ip_hash) uniq "
                   "FROM events WHERE event='pageview' GROUP BY day ORDER BY day DESC LIMIT 30")
        did_by_day = {r["day"]: r for r in q(
            "SELECT day, COUNT(DISTINCT CASE WHEN event IN ('try','start') THEN ip_hash END) started, "
            "COUNT(DISTINCT CASE WHEN event='result' THEN ip_hash END) done "
            "FROM events WHERE event IN ('try','start','result') GROUP BY day")}
        by_device = q("SELECT device, COUNT(DISTINCT ip_hash) n FROM events WHERE event='pageview' GROUP BY device ORDER BY n DESC")
        by_browser = q("SELECT browser, COUNT(DISTINCT ip_hash) n FROM events WHERE event='pageview' GROUP BY browser ORDER BY n DESC")
        by_lang = q("SELECT ui_lang, COUNT(DISTINCT ip_hash) n FROM events WHERE event='pageview' AND ui_lang<>'' GROUP BY ui_lang ORDER BY n DESC")
        by_country = q("SELECT country, COUNT(DISTINCT ip_hash) n FROM events WHERE event='pageview' AND country<>'' GROUP BY country ORDER BY n DESC LIMIT 15")
        feat = {k: totals.get(k, 0) for k in ("transcribe", "tts", "burn", "convert", "summary", "live", "download", "copy", "read_all")}

        # A visit = one visitor on one day (ip_hash is salted per day, no cookies).
        # Its source and landing page come from that day's first pageview.
        visits_sql = """
            WITH first AS (
              SELECT day, ip_hash, MIN(id) id FROM events WHERE event='pageview' GROUP BY day, ip_hash),
            v AS (
              SELECT f.day, f.ip_hash,
                     COALESCE(NULLIF(e.source,''),'(няма данни)') source,
                     COALESCE(NULLIF(e.medium,''),'') medium,
                     COALESCE(NULLIF(e.landing,''),'(няма данни)') landing,
                     COALESCE(NULLIF(e.app,''),'(няма данни)') app, e.visit_n visit_n,
                     EXISTS(SELECT 1 FROM events x WHERE x.day=f.day AND x.ip_hash=f.ip_hash
                            AND x.event IN ('try','transcribe','tts')) used,
                     EXISTS(SELECT 1 FROM events x WHERE x.day=f.day AND x.ip_hash=f.ip_hash
                            AND x.event='result') res,
                     EXISTS(SELECT 1 FROM events x WHERE x.day=f.day AND x.ip_hash=f.ip_hash
                            AND x.event='pro_view') pv,
                     EXISTS(SELECT 1 FROM events x WHERE x.day=f.day AND x.ip_hash=f.ip_hash
                            AND x.event='pro_checkout_start') co,
                     EXISTS(SELECT 1 FROM events x WHERE x.day=f.day AND x.ip_hash=f.ip_hash
                            AND x.event='pro_paid') paid
              FROM first f JOIN events e ON e.id=f.id)
        """
        def by(col):
            return q(visits_sql + f"SELECT {col} k, COUNT(*) n, SUM(used) used, SUM(pv) pv, "
                     f"SUM(res) res, SUM(co) co, SUM(paid) paid FROM v GROUP BY {col} ORDER BY n DESC LIMIT 25")
        by_source = by("source || CASE WHEN medium NOT IN ('','(няма)') THEN ' / ' || medium ELSE '' END")
        by_landing = by("landing")
        by_app = by("app")
        by_return = by("CASE WHEN visit_n=0 THEN '(няма данни)' WHEN visit_n=1 THEN '1. първи ден' "
                       "WHEN visit_n=2 THEN '2. втори ден' WHEN visit_n<=5 THEN '3. от 3 до 5 дни' "
                       "ELSE '4. 6 и повече дни' END")
        # How much went through: seconds of media per kind of result, characters for speech.
        volume = q("SELECT extra k, COUNT(*) n, SUM(amount) a FROM events "
                   "WHERE event='result' AND amount>0 GROUP BY extra ORDER BY a DESC")
        tts_chars = q("SELECT COUNT(*) n, COALESCE(SUM(amount),0) a FROM events WHERE event='tts' AND amount>0")[0]
        # How long people wait, and at which stage (upload, wait, work) they leave.
        waits = q("SELECT event || ' · ' || extra k, COUNT(*) n, CAST(AVG(secs) AS INT) av, MAX(secs) mx "
                  "FROM events WHERE event IN ('result','fail','no_speech','abandon','away') AND app<>'' "
                  "GROUP BY event, extra ORDER BY event, n DESC")
        by_campaign = q("SELECT campaign k, COUNT(DISTINCT day||ip_hash) n FROM events "
                        "WHERE event='pageview' AND campaign<>'' GROUP BY campaign ORDER BY n DESC LIMIT 15")
        fv = q(visits_sql + "SELECT COUNT(*) n, COALESCE(SUM(used),0) used, COALESCE(SUM(pv),0) pv, "
               "COALESCE(SUM(co),0) co, COALESCE(SUM(res),0) res FROM v")[0]
        # Paid is counted once per subscription (it may land on another day than the visit).
        fv["paid"] = totals.get("pro_paid", 0)
        # Where trials start and where they stop (client events: try / result / slow_start).
        steps = q("SELECT event || ' · ' || extra k, COUNT(DISTINCT day||ip_hash) n FROM events "
                  "WHERE event IN ('try','start','result','slow_start','no_speech','tool_open','fail','abandon','away','cta') GROUP BY event, extra ORDER BY event DESC, n DESC")
        seo_cta = q("SELECT extra k, COUNT(*) n FROM events WHERE event='seo_cta' GROUP BY extra ORDER BY n DESC")

    def rows(data, k1, k2):
        if not data: return "<tr><td colspan=2 style='color:#8E8AA4'>—</td></tr>"
        mx = max((r[k2] for r in data), default=1) or 1
        out = ""
        for r in data:
            label = html_escape(str(r[k1] or "—"))
            n = r[k2]
            w = int(100 * n / mx)
            out += (f"<tr><td>{label}</td><td><div class='bar'><div class='barfill' "
                    f"style='width:{w}%'></div><span>{n}</span></div></td></tr>")
        return out

    def pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "·"

    funnel_steps = [("Посещения", fv["n"]), ("Пробвали (файл, пример или текст)", fv["used"]),
                    ("Получили резултат", fv["res"]), ("Видели Pro", fv["pv"]), ("Започнали плащане", fv["co"]), ("Платили", fv["paid"])]
    top = funnel_steps[0][1] or 1
    funnel_html = ""
    prev = None
    for label, n in funnel_steps:
        w = max(int(100 * n / top), 1 if n else 0)
        step = f" · {pct(n, prev)} от предишната" if prev is not None else ""
        funnel_html += (f"<tr><td>{label}</td><td><div class='bar'><div class='barfill' style='width:{w}%'></div>"
                        f"<span>{n}{step}</span></div></td></tr>")
        prev = n

    def attr_rows(data):
        if not data:
            return "<tr><td colspan=7 style='color:#8E8AA4'>Няма данни още</td></tr>"
        return "".join(
            f"<tr><td>{html_escape(str(r['k']))}</td><td>{r['n']}</td><td>{r['used']}</td>"
            f"<td>{r['res']}</td><td>{r['pv']}</td><td>{r['co']}</td><td>{r['paid']}</td></tr>" for r in data)

    attr_head = ("<thead><tr><th>{}</th><th>Посещения</th><th>Пробвали</th><th>Резултат</th><th>Pro видян</th>"
                 "<th>Плащане</th><th>Платили</th></tr></thead>")

    volume_rows = "".join(
        f"<tr><td>{html_escape(str(r['k']))}</td><td>{r['n']}</td><td>{r['a'] / 60:.1f} мин</td></tr>" for r in volume)
    if tts_chars["n"]:
        volume_rows += f"<tr><td>озвучаване</td><td>{tts_chars['n']}</td><td>{tts_chars['a']} знака</td></tr>"
    volume_rows = volume_rows or "<tr><td colspan=3 style='color:#8E8AA4'>Няма данни още</td></tr>"
    wait_rows = "".join(
        f"<tr><td>{html_escape(str(r['k']))}</td><td>{r['n']}</td><td>{r['av']} сек</td><td>{r['mx']} сек</td></tr>"
        for r in waits) or "<tr><td colspan=4 style='color:#8E8AA4'>Няма данни още</td></tr>"

    did = lambda day, k: (did_by_day.get(day) or {k: 0})[k]
    day_rows = "".join(
        f"<tr><td>{r['day']}</td><td>{r['views']}</td><td>{r['uniq']}</td><td>{did(r['day'], 'started')}</td><td>{did(r['day'], 'done')}</td></tr>"
        for r in by_day
    ) or "<tr><td colspan=5 style='color:#8E8AA4'>Няма данни още</td></tr>"

    # The last 30 calendar days, oldest first, days without visits included.
    uniq_by_day = {r["day"]: r["uniq"] for r in by_day}
    days = [(date.today() - timedelta(days=i)).isoformat() for i in range(29, -1, -1)]

    def day_chart(series):
        """Bars per day as inline SVG. series: [(name, colour, {day: n})], one or two of them."""
        W, H, left, top, bottom = 880, 190, 34, 12, 24
        top_n = max([1] + [vals.get(d, 0) for _, _, vals in series for d in days])
        step = max(1, -(-top_n // 4))
        top_n = step * 4
        slot = (W - left - 6) / len(days)
        bar = (slot - 4 - 2 * (len(series) - 1)) / len(series)
        y = lambda n: top + (H - top - bottom) * (1 - n / top_n)
        out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html_escape(", ".join(n for n, _, _ in series))} по дни">']
        for n in range(0, top_n + 1, step):
            out.append(f'<line x1="{left}" x2="{W - 6}" y1="{y(n):.1f}" y2="{y(n):.1f}" stroke="rgba(255,255,255,.07)"/>'
                       f'<text x="{left - 6}" y="{y(n) + 4:.1f}" text-anchor="end">{n}</text>')
        for i, d in enumerate(days):
            x0 = left + i * slot + 2
            label = f"{d[8:]}.{d[5:7]}"
            if i % 5 == 4 or i == 0:
                out.append(f'<text x="{x0 + (slot - 4) / 2:.1f}" y="{H - 7}" text-anchor="middle">{label}</text>')
            for k, (name, colour, vals) in enumerate(series):
                n = vals.get(d, 0)
                h = max(0, y(0) - y(n))
                x = x0 + k * (bar + 2)
                out.append(f'<g><title>{label}: {n} {html_escape(name.lower())}</title>'
                           f'<rect x="{x:.1f}" y="{top}" width="{bar:.1f}" height="{H - top - bottom}" fill="transparent"/>'
                           + (f'<rect x="{x:.1f}" y="{y(n):.1f}" width="{bar:.1f}" height="{h:.1f}" rx="{min(3, bar / 2, h / 2):.1f}" fill="{colour}"/>' if n else "")
                           + "</g>")
        out.append("</svg>")
        legend = "".join(f'<span><i style="background:{c}"></i>{html_escape(n)}</span>' for n, c, _ in series) if len(series) > 1 else ""
        return f'<div class="chart">{"<div class=legend>" + legend + "</div>" if legend else ""}{"".join(out)}</div>'

    chart_visitors = day_chart([("Посетители", "#8B7BFF", uniq_by_day)])
    chart_did = day_chart([("Започнали", "#8B7BFF", {d: did(d, "started") for d in days}),
                           ("Получили резултат", "#CF8A2A", {d: did(d, "done") for d in days})])

    html = f"""<!DOCTYPE html><html lang="bg"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EditorTools — Статистика</title>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; background:#0E0C18; color:#E8E8F0; padding:32px 20px 80px; }}
  .wrap {{ max-width:920px; margin:0 auto; }}
  h1 {{ font-size:1.5rem; margin-bottom:4px; }}
  .sub {{ color:#8E8AA4; font-size:.85rem; margin-bottom:28px; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:14px; margin-bottom:32px; }}
  .card {{ background:#1A1726; border:1px solid rgba(255,255,255,.08); border-radius:14px; padding:18px; }}
  .card .n {{ font-size:1.9rem; font-weight:700; }}
  .card .l {{ color:#9A96B0; font-size:.8rem; margin-top:2px; }}
  .card .accent {{ color:#8B7BFF; }}
  h2 {{ font-size:1rem; margin:28px 0 12px; color:#DEDCEA; }}
  table {{ width:100%; border-collapse:collapse; background:#1A1726; border:1px solid rgba(255,255,255,.08); border-radius:12px; overflow:hidden; }}
  th,td {{ text-align:left; padding:10px 14px; font-size:.85rem; border-bottom:1px solid rgba(255,255,255,.05); }}
  th {{ color:#8E8AA4; font-weight:600; font-size:.72rem; text-transform:uppercase; letter-spacing:.05em; }}
  tr:last-child td {{ border-bottom:none; }}
  .bar {{ position:relative; background:rgba(255,255,255,.05); border-radius:6px; height:22px; display:flex; align-items:center; }}
  .barfill {{ position:absolute; left:0; top:0; height:100%; background:linear-gradient(90deg,#5B4BE8,#7C6BFF); border-radius:6px; }}
  .bar span {{ position:relative; padding-left:8px; font-size:.8rem; font-weight:600; }}
  .chart {{ background:#1A1726; border:1px solid rgba(255,255,255,.08); border-radius:12px; padding:14px 12px 8px; }}
  .chart svg {{ display:block; width:100%; height:auto; }}
  .chart text {{ fill:#9A96B0; font-size:11px; font-family:inherit; }}
  .chart g:hover rect[fill="transparent"] {{ fill:rgba(255,255,255,.06); }}
  .legend {{ display:flex; gap:16px; font-size:.8rem; color:#DEDCEA; margin:0 0 8px 34px; }}
  .legend i {{ display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:6px; }}
  .scroll {{ overflow-x:auto; }}
  .scroll td:not(:first-child), .scroll th:not(:first-child) {{ text-align:right; }}
  .grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
  @media(max-width:640px){{ .grid2{{grid-template-columns:1fr}} }}
</style></head><body><div class="wrap">
  <h1>📊 EditorTools — Статистика</h1>
  <div class="sub">Анонимна аналитика · без бисквитки · IP-та се хешират дневно</div>
  <div class="cards">
    <div class="card"><div class="n accent">{total_views}</div><div class="l">Общо посещения</div></div>
    <div class="card"><div class="n">{uniq_all}</div><div class="l">Уникални потребители</div></div>
    <div class="card"><div class="n">{today_views}</div><div class="l">Днес посещения</div></div>
    <div class="card"><div class="n">{today_uniq}</div><div class="l">Днес уникални</div></div>
  </div>
  <h2>👥 Посетители по дни (30 дни)</h2>
  {chart_visitors}
  <h2>▶️ Започнали и получили резултат по дни (посетители)</h2>
  {chart_did}
  <div class="sub" style="margin-top:6px">Разликата между двете колони е хората, които са започнали и не са стигнали до резултат. Числата по дни са и в таблицата най-долу.</div>
  <h2>🛠 Използване на функции</h2>
  <div class="cards">
    <div class="card"><div class="n">{feat['transcribe']}</div><div class="l">Транскрипции</div></div>
    <div class="card"><div class="n">{feat['tts']}</div><div class="l">TTS генерации</div></div>
    <div class="card"><div class="n">{feat['burn']}</div><div class="l">Видеа със субтитри</div></div>
    <div class="card"><div class="n">{feat['convert']}</div><div class="l">MP3, компресиране и чист звук</div></div>
    <div class="card"><div class="n">{feat['summary']}</div><div class="l">Резюмета</div></div>
    <div class="card"><div class="n">{feat['live']}</div><div class="l">Live записи</div></div>
    <div class="card"><div class="n">{feat['download']}</div><div class="l">Изтегляния</div></div>
  </div>
  <h2>🔻 Фуния (посетител на ден)</h2>
  <table><tbody>{funnel_html}</tbody></table>
  <h2>🧪 Стъпки на пробата (посетители)</h2>
  <table><tbody>{rows(steps,'k','n')}</tbody></table>
  <div class="sub" style="margin-top:6px">try = започнал (file, sample, tts) · result = получил резултат · slow_start = чакал над 8 секунди · no_speech = файл без говор или без звук · tool_open = отворен инструмент от горния ред · fail = неуспех (upload, conn, lost, server:код, error) · cta = карта към EditorTools при лимит и молба за оценка (view, go, no)</div>
  <div class="sub" style="margin-top:6px">start = натиснал бутона на инструмент (преди качването) · abandon = затворил страницата, докато чака · away = минал в друго приложение, докато чака; след двоеточието е етапът: upload (качване), wait (на опашка), work (обработка)</div>
  <h2>⏱ Чакане и отказване</h2>
  <div class="scroll"><table><thead><tr><th>Събитие</th><th>Брой</th><th>Средно</th><th>Най-дълго</th></tr></thead><tbody>{wait_rows}</tbody></table></div>
  <h2>📦 Обем (резултати)</h2>
  <div class="scroll"><table><thead><tr><th>Вид</th><th>Брой</th><th>Общо</th></tr></thead><tbody>{volume_rows}</tbody></table></div>
  <h2>📲 По приложение</h2>
  <div class="scroll"><table>{attr_head.format('Приложение')}<tbody>{attr_rows(by_app)}</tbody></table></div>
  <div class="sub" style="margin-top:6px">app: = отворено от приложение в Google Play, web: = в браузър; после кое приложение (main, subs, vertical, text, clean, pauses)</div>
  <h2>🔁 Връщат ли се</h2>
  <div class="scroll"><table>{attr_head.format('Кой ден с посещение е това')}<tbody>{attr_rows(by_return)}</tbody></table></div>
  <div class="sub" style="margin-top:6px">Броячът е в браузъра на посетителя (първи ден и брой дни с посещение), без личен номер. Мери от деня на пускането.</div>
  <h2>🧭 По източник</h2>
  <div class="scroll"><table>{attr_head.format('Източник')}<tbody>{attr_rows(by_source)}</tbody></table></div>
  <h2>🚪 По входна страница</h2>
  <div class="scroll"><table>{attr_head.format('Страница')}<tbody>{attr_rows(by_landing)}</tbody></table></div>
  <div class="grid2">
    <div><h2>🏷 Кампании (utm_campaign)</h2><table><tbody>{rows(by_campaign,'k','n')}</tbody></table></div>
    <div><h2>👉 Бутон към инструмента от SEO страница</h2><table><tbody>{rows(seo_cta,'k','n')}</tbody></table></div>
  </div>
  <div class="grid2">
    <div><h2>📱 Устройство</h2><table><tbody>{rows(by_device,'device','n')}</tbody></table></div>
    <div><h2>🌐 Браузър</h2><table><tbody>{rows(by_browser,'browser','n')}</tbody></table></div>
  </div>
  <div class="grid2">
    <div><h2>🗣 Език на интерфейса</h2><table><tbody>{rows(by_lang,'ui_lang','n')}</tbody></table></div>
    <div><h2>📍 Държава</h2><table><tbody>{rows(by_country,'country','n')}</tbody></table></div>
  </div>
  <h2>📅 Последни 30 дни</h2>
  <table><thead><tr><th>Ден</th><th>Посещения</th><th>Уникални</th><th>Започнали</th><th>С резултат</th></tr></thead><tbody>{day_rows}</tbody></table>
</div></body></html>"""
    return html


app.mount("/sample", StaticFiles(directory=Path(__file__).parent / "sample"), name="sample")
app.mount("/icons", StaticFiles(directory=Path(__file__).parent / "icons"), name="icons")


@app.get("/manifest.json")
async def manifest():
    return FileResponse(Path(__file__).parent / "manifest.json", media_type="application/manifest+json")


@app.get("/consent.js")
async def consent_js():
    return FileResponse(Path(__file__).parent / "consent.js", media_type="application/javascript")


@app.get("/sw.js")
async def service_worker():
    return FileResponse(Path(__file__).parent / "sw.js", media_type="application/javascript")


@app.get("/privacy.html", response_class=HTMLResponse)
async def privacy():
    with open(Path(__file__).parent / "privacy.html", encoding="utf-8") as f:
        return f.read()


# Google Play checks that the policy names the exact app, so these apps have their own page.
PRIVACY_APPS = {
    "clean-audio": {
        "NAME": "Remove Background Noise", "PACKAGE": "online.editortools.cleanaudio",
        "ALSO": "Clean Audio, Чист звук, Ton säubern, Son propre, Audio limpio, Áudio limpo (EditorTools)",
        "PURPOSE": "reduce the background noise and even out the volume of the voice",
    },
    "no-pauses": {
        "NAME": "Cut Silence from Video", "PACKAGE": "online.editortools.nopauses",
        "ALSO": "No Pauses, Без паузи, Ohne Pausen, Sans pauses, Sin pausas, Sem pausas (EditorTools)",
        "PURPOSE": "cut the long silences out of it",
    },
}


@app.get("/privacy-{key}.html", response_class=HTMLResponse)
async def privacy_app(key: str):
    info = PRIVACY_APPS.get(key)
    if not info:
        raise HTTPException(404)
    html = (Path(__file__).parent / "privacy-app.html").read_text(encoding="utf-8")
    for name, value in info.items():
        html = html.replace("{{" + name + "}}", value)
    return html


@app.get("/.well-known/assetlinks.json")
async def assetlinks():
    path = Path(__file__).parent / ".well-known" / "assetlinks.json"
    if path.exists():
        return FileResponse(path, media_type="application/json")
    return []


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7979))
    host = "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"
    uvicorn.run(app, host=host, port=port, log_level="warning")
