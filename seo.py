"""Landing pages for search engines in 5 languages, plus robots.txt and sitemap.xml.

Each page: one task, H1, title, meta description, short explanation,
FAQ (schema.org FAQPage) and a button to the tool, which opens in the page's language.
The text lives in seo_pages.py.
"""
import html
import json

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, PlainTextResponse, Response

from seo_pages import APP, SUBS_APP_URL, FREE, FREE_BURN, KEYS, LANG_NAME, LANGS, PAGES, UI

SITE = "https://www.editortools.online"
LASTMOD = "2026-12-24"
router = APIRouter()
X_DEFAULT = "en"  # hreflang x-default: the English version


CSS = """
:root{--page:#F4F4F1;--surface:#FFFFFF;--ink:#17171C;--body:#46454F;--muted:#8A8A94;
--border:#EFEFEA;--accent:#5B4BE8;--accent-ink:#4B3CC4;--accent-soft:#F3F0FF}
@media (prefers-color-scheme:dark){:root{--page:#0E0C18;--surface:#1A1726;--ink:#F4F3F9;
--body:#CBC8DB;--muted:#9A96B0;--border:rgba(255,255,255,.08);--accent:#8B7BFF;
--accent-ink:#C6BCFF;--accent-soft:rgba(124,107,255,.15)}}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Geist,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--page);
color:var(--body);line-height:1.6}
.wrap{max-width:760px;margin:0 auto;padding:24px 16px 64px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:36px}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);font-weight:800;text-decoration:none}
.brand img{width:32px;height:32px;border-radius:9px}
.top-link{color:var(--accent-ink);font-size:14px;font-weight:600;text-decoration:none}
h1{color:var(--ink);font-size:clamp(28px,6vw,42px);line-height:1.15;letter-spacing:-.02em;margin-bottom:16px}
.lead{font-size:18px;margin-bottom:24px}
.cta{display:inline-block;background:var(--accent);color:#fff;font-weight:700;font-size:16px;
padding:14px 24px;border-radius:12px;text-decoration:none}
.cta:hover{filter:brightness(1.08)}
.note{color:var(--muted);font-size:14px;margin-top:10px}
h2{color:var(--ink);font-size:22px;margin:44px 0 14px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:20px 22px}
ol,ul{padding-left:22px}
li{margin:6px 0}
details{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:14px 18px;margin-bottom:10px}
summary{color:var(--ink);font-weight:700;cursor:pointer}
details p{margin-top:8px}
.more{display:flex;flex-wrap:wrap;gap:10px}
.more a{background:var(--accent-soft);color:var(--accent-ink);padding:9px 14px;border-radius:10px;
text-decoration:none;font-weight:600;font-size:14px}
.app{display:flex;align-items:center;gap:16px;margin-top:28px}
.app img{width:56px;height:56px;border-radius:14px;flex:none}
.app b{color:var(--ink);display:block;margin-bottom:2px}
.app p{font-size:15px;margin-bottom:10px}
.play{display:inline-flex;align-items:center;gap:8px;background:#000;color:#fff;border:1px solid rgba(255,255,255,.25);
border-radius:9px;padding:6px 14px 6px 10px;text-decoration:none;line-height:1.05}
.play small{display:block;font-size:9px;text-transform:uppercase;letter-spacing:.05em;color:#E8E8F0}
.play span{font-size:16px;font-weight:600}
footer{margin-top:56px;color:var(--muted);font-size:13px}
footer a{color:var(--accent-ink)}
footer p{margin-top:6px}
"""

# Same anonymous analytics as the tool: no cookies, no storage.
TRACK_JS = """
(function(){try{var q=new URLSearchParams(location.search),f=new FormData();
f.append('event','pageview');f.append('ui_lang','__LANG__');
var tz='';try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
f.append('country',tz);f.append('path',location.pathname);f.append('ref',document.referrer||'');
['utm_source','utm_medium','utm_campaign'].forEach(function(k){f.append(k,q.get(k)||'')});
fetch('/track',{method:'POST',body:f,keepalive:true}).catch(function(){});
document.querySelectorAll('a.cta,a.play').forEach(function(a){a.addEventListener('click',function(){
var g=new FormData();g.append('event','seo_cta');g.append('ui_lang','__LANG__');g.append('extra',(a.dataset.app?'play:':'')+location.pathname);
g.append('path',location.pathname);fetch('/track',{method:'POST',body:g,keepalive:true}).catch(function(){})})})
}catch(e){}})();
"""




def _e(s: str) -> str:
    return html.escape(s, quote=True)


def path_of(lang: str, key: str) -> str:
    return f"/{lang}/{PAGES[lang][key]['slug']}"


def tool_href(lang: str, key: str) -> str:
    """The tool itself, with the interface in the page's language."""
    return f"/?lang={lang}" + PAGES[lang][key].get("anchor", "")


def _answer(lang: str, a: str) -> str:
    return {"FREE": FREE[lang], "FREE_BURN": FREE_BURN[lang]}.get(a, a)


def alternates(key: str) -> list[tuple[str, str]]:
    """(hreflang, absolute url) for every language version of a page, plus x-default."""
    alts = [(lang, SITE + path_of(lang, key)) for lang in LANGS]
    return alts + [("x-default", SITE + path_of(X_DEFAULT, key))]


def render(lang: str, key: str) -> str:
    p, ui = PAGES[lang][key], UI[lang]
    url = SITE + path_of(lang, key)
    href = tool_href(lang, key)
    faq_items = [(q, _answer(lang, a)) for q, a in p["faq"]]
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq_items
        ],
    }
    ld = json.dumps(faq_ld, ensure_ascii=False).replace("</", "<\\/")
    hreflang = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{u}">' for h, u in alternates(key))
    og_alt = "\n".join(f'<meta property="og:locale:alternate" content="{UI[l]["locale"]}">'
                       for l in LANGS if l != lang)
    steps = "".join(f"<li>{_e(s)}</li>" for s in p["steps"])
    uses = "".join(f"<li>{_e(s)}</li>" for s in p["uses"])
    faq = "".join(f"<details><summary>{_e(q)}</summary><p>{_e(a)}</p></details>" for q, a in faq_items)
    more = "".join(f'<a href="{path_of(lang, k)}">{_e(PAGES[lang][k]["nav"])}</a>' for k in KEYS if k != key)
    langs = " · ".join(f'<a href="{path_of(l, key)}" hreflang="{l}" lang="{l}">{LANG_NAME[l]}</a>'
                       for l in LANGS if l != lang)
    note = ui[p.get("note", "note")]
    track = TRACK_JS.replace("__LANG__", lang)
    app = ""
    if key == "burn":
        a = APP[lang]
        app = (f'<div class="card app"><img src="/icons/subs-192.png?v=3" alt="" width="56" height="56">'
               f'<div><b>{_e(a["title"])}</b><p>{_e(a["text"])}</p>'
               f'<a class="play" href="{SUBS_APP_URL}&amp;hl={lang}" target="_blank" rel="noopener" data-app="subs">'
               f'<svg width="18" height="20" viewBox="0 0 18 20" aria-hidden="true"><path fill="#34A853" d="M0 1v18l10-9z"/>'
               f'<path fill="#FBBC04" d="M14 6 10 10l4 4 3.4-2c.8-.5.8-1.5 0-2z"/><path fill="#EA4335" d="M0 19l10-9 4 4-12 6.8c-.8.4-1.5.2-2-1.8z"/>'
               f'<path fill="#4285F4" d="M0 1l10 9 4-4L2 .2C1.2-.2.4 0 0 1z"/></svg>'
               f'<div><small>{_e(a["top"])}</small><span>{_e(a["name"])}</span></div></a></div></div>')
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head>
<meta charset="UTF-8">
<script src="/consent.js"></script>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{_e(p['title'])}</title>
<meta name="description" content="{_e(p['desc'])}">
<link rel="canonical" href="{url}">
{hreflang}
<meta property="og:type" content="website">
<meta property="og:locale" content="{ui['locale']}">
{og_alt}
<meta property="og:title" content="{_e(p['h1'])} | EditorTools">
<meta property="og:description" content="{_e(p['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/icons/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{_e(p['h1'])} | EditorTools">
<meta name="twitter:description" content="{_e(p['desc'])}">
<meta name="twitter:image" content="{SITE}/icons/og-image.png">
<meta name="theme-color" content="#5B4BE8">
<link rel="icon" href="/icons/icon-192.png?v=2">
<link rel="apple-touch-icon" href="/icons/icon-192.png?v=2">
<style>{CSS}</style>
<script type="application/ld+json">{ld}</script>
</head><body><div class="wrap">
<header>
  <a class="brand" href="/?lang={lang}"><img src="/icons/icon-192.png?v=2" alt="" width="32" height="32">EditorTools</a>
  <a class="top-link" href="{href}">{_e(ui['to_tool'])}</a>
</header>
<main>
  <h1>{_e(p['h1'])}</h1>
  <p class="lead">{_e(p['lead'])}</p>
  <a class="cta" href="{href}">{_e(p['cta'])}</a>
  <p class="note">{_e(note)}</p>
  {app}

  <h2>{_e(ui['how'])}</h2>
  <div class="card"><ol>{steps}</ol></div>

  <h2>{_e(p['uses_title'])}</h2>
  <div class="card"><ul>{uses}</ul></div>

  <h2>{_e(ui['faq'])}</h2>
  {faq}

  <h2>{_e(ui['try'])}</h2>
  <a class="cta" href="{href}">{_e(p['cta'])}</a>

  <h2>{_e(ui['more'])}</h2>
  <div class="more">{more}</div>
</main>
<footer><p class="langs">{_e(ui['langs'])}: {langs}</p>
<p>© 2026 EditorTools · <a href="/privacy.html">{_e(ui['privacy'])}</a> ·
<a href="#" onclick="etConsentOpen();return false">{_e(ui['cookies'])}</a> ·
<a href="mailto:support@editortools.online">support@editortools.online</a></p></footer>
</div>
<script>{track}</script>
</body></html>"""


_cache = {path_of(lang, key): render(lang, key) for lang in LANGS for key in KEYS}


def _page(path: str):
    async def handler():
        return HTMLResponse(_cache[path])
    return handler


for _path in _cache:
    router.add_api_route(_path, _page(_path), methods=["GET"], response_class=HTMLResponse)


@router.get("/robots.txt", response_class=PlainTextResponse)
async def robots():
    return ("User-agent: *\n"
            "Allow: /\n"
            "Disallow: /stats\n"
            "Disallow: /pro/\n"
            "Disallow: /stream/\n"
            f"\nSitemap: {SITE}/sitemap.xml\n")


@router.get("/sitemap.xml")
async def sitemap():
    def item(loc, prio, alt=""):
        return (f"<url><loc>{loc}</loc>{alt}<lastmod>{LASTMOD}</lastmod>"
                f"<priority>{prio}</priority></url>")

    items = [item(SITE + "/", "1.0")]
    for key in KEYS:
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>' for h, u in alternates(key))
        items += [item(SITE + path_of(lang, key), "0.8", alt) for lang in LANGS]
    items.append(item(SITE + "/privacy.html", "0.2"))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(items) + "\n</urlset>\n")
    return Response(xml, media_type="application/xml")
