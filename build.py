#!/usr/bin/env python3
"""Builds the TVK mix console and the mix pages.

  python3 build.py            writes the live site: home pages, /mixes/, /es/mixes/, sitemap
  python3 build.py --preview  writes the same pages under /preview/ (noindex, not in the sitemap)

Data lives in data/mixes.json (one entry per mix) and data/tracklists.txt (the tracks).
To add a mix: add an entry at the top of mixes.json, add its block to tracklists.txt, run this.
"""
import html, json, re, sys, time, unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
PREVIEW = "--preview" in sys.argv
BASE = "/preview" if PREVIEW else ""
OUT = ROOT / "preview" if PREVIEW else ROOT
SITE = "https://djtvk.com"
V = str(int(time.time()))
WA = "34607157745"
e = lambda s: html.escape(str(s), quote=True)

TXT = {
    "en": dict(
        label="Mixes", h2="{n} mixes. <b>Every track listed.</b>",
        intro="Press play and it stays on this page. Tap any track in the list to jump straight to it.",
        pick="Pick a mix. It plays above.", play="Play the mix", first="Starts with", tracks="tracks",
        page="Full tracklist page", yt="Watch on YouTube", all="All mixes on YouTube",
        sun="Sunset", sun_s="Afro House &amp; Melodic House", night="After dark", night_s="Melodic house and techno",
        back="All mixes", cta_h="This sound, <b>at your event</b>",
        cta_p="Beach club, rooftop, club night or private party on the Costa del Sol. Tell me the venue and the date. I reply fast on WhatsApp.",
        wa="Message on WhatsApp", wa_text="Hi TVK, I'd like to book you.\n\nVenue or event: \nDate: ",
        more="More mixes", more_h="Keep <b>listening</b>",
        title="{a}: {t} Tracklist | DJ TVK",
        meta="Listen here and see the full tracklist with timestamps: {n} tracks, {d}. {desc}",
        alt="{t} with {a}. DJ mix by TVK",
    ),
    "es": dict(
        label="Sesiones", h2="{n} sesiones. <b>Con todos los temas.</b>",
        intro="Dale al play y suena aquí mismo. Toca cualquier tema de la lista para saltar directo a él.",
        pick="Elige una sesión. Suena arriba.", play="Reproducir la sesión", first="Empieza con", tracks="temas",
        page="Página con el tracklist", yt="Ver en YouTube", all="Todas las sesiones en YouTube",
        sun="Atardecer", sun_s="Afro House &amp; Melodic House", night="Noche", night_s="Melodic house y techno",
        back="Todas las sesiones", cta_h="Este sonido, <b>en tu evento</b>",
        cta_p="Beach club, rooftop, noche de club o fiesta privada en la Costa del Sol. Cuéntame el lugar y la fecha. Respondo rápido por WhatsApp.",
        wa="Escríbeme por WhatsApp", wa_text="Hola TVK, me gustaría contratarte.\n\nLocal o evento: \nFecha: ",
        more="Más sesiones", more_h="Sigue <b>escuchando</b>",
        title="{a}: {t}, tracklist | DJ TVK",
        meta="Escúchala aquí y mira el tracklist completo con tiempos: {n} temas, {d}. {desc}",
        alt="{t} con {a}. Sesión de DJ TVK",
    ),
}


def slugify(s):
    s = s.replace("Ø", "O").replace("ø", "o").replace("&", " ")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def secs(t):
    p = [int(x) for x in t.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def fmt(s):
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return (f"{h}:{m:02d}" if h else f"{m}") + f":{x:02d}"


def dur(s):
    m = round(s / 60)
    return (f"{m // 60} h" + (f" {m % 60} min" if m % 60 else "")) if m >= 60 else f"{m} min"


def load():
    mixes = json.loads((ROOT / "data/mixes.json").read_text(encoding="utf8"))
    tl, cur = {}, None
    for ln in (ROOT / "data/tracklists.txt").read_text(encoding="utf8").split("\n"):
        if ln.startswith("## "):
            cur = ln[3:].strip(); tl[cur] = []
        elif cur and (m := re.match(r"^(\d{1,2}:\d{2}(?::\d{2})?) (.+)$", ln)):
            artist, sep, name = m.group(2).partition(" - ")
            assert sep, f"no ' - ' in: {ln}"
            tl[cur].append([secs(m.group(1)), artist.strip(), name.strip()])
    seen = set()
    for m in mixes:
        m["tracks"] = tl[m["id"]]
        assert m["tracks"] and m["tracks"][0][0] == 0, m["id"]
        assert all(a[0] < b[0] for a, b in zip(m["tracks"], m["tracks"][1:])), m["id"]
        assert m["tracks"][-1][0] < m["len"], m["id"]
        m["slug"] = slugify(m["title"]) + "-" + slugify(" ".join(m["artists"][:2]))
        assert m["slug"] not in seen, m["slug"]
        seen.add(m["slug"])
    return mixes


def px(lang):
    return BASE + ("/es" if lang == "es" else "")


def thumb(i):
    return f"https://i.ytimg.com/vi/{i}/maxresdefault.jpg"


IMG_FB = "this.onerror=null;this.src=this.src.replace('maxresdefault','hqdefault')"


def console(m, lang, page_link=True):
    t = TXT[lang]
    tr = m["tracks"]
    end = lambda i: tr[i + 1][0] if i + 1 < len(tr) else m["len"]
    segs = "".join(f'<button class="cx-seg" style="flex-grow:{max(1, end(i) - x[0])}" data-i="{i}" aria-label="{e(fmt(x[0]) + " " + x[1] + " - " + x[2])}"><b></b></button>' for i, x in enumerate(tr))
    rows = "".join(f'<li><button class="cx-tr" data-i="{i}"><time datetime="PT{x[0]}S">{fmt(x[0])}</time><span>{e(x[2])}<em>{e(x[1])}</em></span></button></li>' for i, x in enumerate(tr))
    foot = (f'<a class="pg" href="{px(lang)}/mixes/{m["slug"]}/">{t["page"]} →</a>' if page_link else "") + f'<a href="https://www.youtube.com/watch?v={m["id"]}" target="_blank" rel="noopener">{t["yt"]}</a>'
    label = e(", ".join(m["artists"]) + " | " + m["title"])
    return f'''<div class="cx" id="cx" data-side="{m["side"]}" data-id="{m["id"]}" data-base="{BASE}">
<div class="cx-stage">
<div class="cx-screen" role="button" tabindex="0" aria-label="{t["play"]}: {label}"><img alt="" src="{thumb(m["id"])}" onerror="{IMG_FB}"><span class="cx-go"><i></i><span>{t["play"]}</span></span></div>
<div class="cx-now"><p class="k">{t["first"]}</p><p class="t">{e(tr[0][2])}<span>{e(tr[0][1])}</span></p></div>
<div class="cx-line">{segs}</div>
<div class="cx-ends"><span>0:00</span><span>{fmt(m["len"])}</span></div>
</div>
<div class="cx-side"><div class="cx-in">
<div class="cx-head"><p class="a">{e(", ".join(m["artists"]))}</p><p class="s">{e(m["title"])}</p><p class="m">{len(tr)} {t["tracks"]} · {dur(m["len"])}</p></div>
<ol class="cx-list">{rows}</ol>
<div class="cx-foot" data-page="{1 if page_link else 0}">{foot}</div>
</div></div>
</div>'''


def card(m, lang, hidden=False):
    t = TXT[lang]
    a = e(", ".join(m["artists"]))
    return (f'<a class="cx-card" data-id="{m["id"]}" data-side="{m["side"]}"{" hidden" if hidden else ""} href="{px(lang)}/mixes/{m["slug"]}/">'
            f'<img loading="lazy" alt="{e(t["alt"].format(t=m["title"], a=", ".join(m["artists"])))}" src="{thumb(m["id"])}" onerror="{IMG_FB}">'
            f'<span class="b"><span class="a">{a}</span><span class="s">{e(m["title"])}</span><span class="m">{len(m["tracks"])} {t["tracks"]} · {dur(m["len"])}</span></span></a>')


def home_section(mixes, lang):
    t = TXT[lang]
    first = next(m for m in mixes if m["side"] == "sun" and m.get("best"))
    order = sorted(mixes, key=lambda m: not m.get("best"))
    cards = "".join(card(m, lang, hidden=m["side"] != "sun") for m in order)
    yt = '<svg class="i"><use href="#youtube"/></svg>'
    return f'''<!--MIXES-->
<section id="best" class="alt"><span id="mixes"></span><div class="wrap">
<p class="label">{t["label"]}</p>
<h2>{t["h2"].format(n=len(mixes))}</h2>
<p class="intro">{t["intro"]}</p>
{console(first, lang)}
<div class="cx-bar"><div class="tabs" role="tablist">
<button class="tab on" data-p="sun" role="tab" data-umami-event="Mood tab" data-umami-event-tab="Sunset"><span>{t["sun"]}</span><small>{t["sun_s"]}</small></button>
<button class="tab night" data-p="night" role="tab" data-umami-event="Mood tab" data-umami-event-tab="After dark"><span>{t["night"]}</span><small>{t["night_s"]}</small></button>
</div><p>{t["pick"]}</p></div>
<div class="cx-shelf" data-live="1">{cards}</div>
<a class="more" data-umami-event="All mixes on YouTube" href="https://www.youtube.com/@TVK.music.official" target="_blank" rel="noopener">{yt}<span>{t["all"]}</span></a>
</div></section>
<!--/MIXES-->

'''


SCRIPTS = f'<script src="/assets/mixdata.js?v={V}"></script>\n<script src="/assets/console.js?v={V}"></script>'
CSS = f'<link rel="stylesheet" href="/assets/mix.css?v={V}">'
RE_UMAMI = re.compile(r'<script>/\* Owner switch.*?</script>\s*<script[^>]*cloud\.umami\.is[^>]*></script>', re.S)
RE_CF = re.compile(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->", re.S)


def build_home(mixes, lang):
    src = ROOT / ("es/index.html" if lang == "es" else "index.html")
    h = src.read_text(encoding="utf8")
    sec = home_section(mixes, lang)
    if "<!--MIXES-->" in h:
        h = re.sub(r"<!--MIXES-->.*?<!--/MIXES-->\n*", lambda _: sec, h, flags=re.S)
    else:
        h, n = re.subn(r'<section id="best">.*?(?=<section id="music">)', lambda _: sec, h, flags=re.S)
        assert n == 1, "old mix sections not found"
        h, n = re.subn(r"const M=window\.TVK_MIXES.*?show\(\"sun\"\);\n", "", h, flags=re.S)
        assert n == 1, "old mix script not found"
    h, n = re.subn(r'<script src="/(?:mixes\.js|assets/mixdata\.js)\?v=\d+"></script>(\s*<script src="/assets/console\.js\?v=\d+"></script>)?', lambda _: SCRIPTS, h)
    assert n == 1, "script tag not found"
    h = re.sub(r'<link rel="stylesheet" href="/assets/mix\.css\?v=\d+">\n?', "", h)
    h = h.replace("</head>", CSS + "\n</head>", 1)
    if PREVIEW:
        h = h.replace("<title>", '<meta name="robots" content="noindex,nofollow">\n<title>', 1)
        h = RE_UMAMI.sub("", h); h = RE_CF.sub("", h)
        h = h.replace('location.replace("/es/"', f'location.replace("{BASE}/es/"')
        h = re.sub(r'(<div class="lang">.*?</div>)', lambda m: m.group(1).replace('href="/es/"', f'href="{BASE}/es/"').replace('href="/"', f'href="{BASE}/"'), h, flags=re.S)
    out = OUT / ("es/index.html" if lang == "es" else "index.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h, encoding="utf8")


def parts():
    h = (ROOT / "index.html").read_text(encoding="utf8")
    es = (ROOT / "es/index.html").read_text(encoding="utf8")
    body = h[h.find("<body>"):]
    g = lambda rx, s=h: re.search(rx, s, re.S).group(0)
    return dict(
        style=re.search(r"<style>(.*?)</style>", h, re.S).group(1),
        sprite=g(r"<svg width=\"0\".*?</svg>", body),
        nav={"en": g(r'<nav class="nav">.*?</nav>'), "es": g(r'<nav class="nav">.*?</nav>', es)},
        footer={"en": g(r"<footer>.*?</footer>"), "es": g(r"<footer>.*?</footer>", es)},
        icons=g(r'<link rel="icon".*?apple-touch-icon\.png">'),
        fonts=g(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">.*?rel="stylesheet">'),
        umami="" if PREVIEW else RE_UMAMI.search(h).group(0),
        cf="" if PREVIEW else RE_CF.search(h).group(0),
    )


def jsonld(m, lang, url):
    desc = m["desc_es"] if lang == "es" else m["desc"]
    name = ", ".join(m["artists"]) + " | " + m["title"]
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "VideoObject", "name": name, "description": desc, "thumbnailUrl": thumb(m["id"]),
         "uploadDate": m["date"], "duration": f'PT{m["len"]}S', "embedUrl": f'https://www.youtube.com/embed/{m["id"]}',
         "contentUrl": f'https://www.youtube.com/watch?v={m["id"]}', "inLanguage": lang,
         "hasPart": [{"@type": "Clip", "name": f"{a} - {n}", "startOffset": s, "endOffset": (m["tracks"][i + 1][0] if i + 1 < len(m["tracks"]) else m["len"]), "url": f"{url}?t={s}"} for i, (s, a, n) in enumerate(m["tracks"])]},
        {"@type": "MusicPlaylist", "name": name, "url": url, "numTracks": len(m["tracks"]),
         "creator": {"@type": "MusicGroup", "name": "TVK", "@id": SITE + "/#tvk"},
         "track": [{"@type": "MusicRecording", "name": n, "byArtist": {"@type": "MusicGroup", "name": a}} for s, a, n in m["tracks"]]},
    ]}, ensure_ascii=False)


def build_mix(m, mixes, lang, P):
    t = TXT[lang]
    desc = m["desc_es"] if lang == "es" else m["desc"]
    arts = ", ".join(m["artists"])
    path = f'/mixes/{m["slug"]}/'
    url = SITE + ("/es" if lang == "es" else "") + path
    en_u, es_u = BASE + path, BASE + "/es" + path
    meta = t["meta"].format(n=len(m["tracks"]), d=dur(m["len"]), desc=desc)
    if len(meta) > 160:
        meta = meta[:157].rsplit(" ", 1)[0] + "..."
    nav = P["nav"][lang].replace('<div class="logo">', f'<div class="logo"><a href="{px(lang)}/" aria-label="TVK">', 1).replace('alt="TVK"></div>', 'alt="TVK"></a></div>', 1)
    langs = (f'<div class="lang"><a href="{en_u}" hreflang="en" data-l="en"{" class=\"on\"" if lang == "en" else ""}>EN</a>'
             f'<a href="{es_u}" hreflang="es" data-l="es"{" class=\"on\"" if lang == "es" else ""}>ES</a></div>')
    nav = re.sub(r'<div class="lang">.*?</div>', lambda _: langs, nav, flags=re.S)
    same = [x for x in mixes if x["side"] == m["side"]]
    i = same.index(m)
    rel = [same[(i + k) % len(same)] for k in range(1, 5)]
    wa = f"https://wa.me/{WA}?text=" + __import__("urllib.parse").parse.quote(t["wa_text"])
    robots = '<meta name="robots" content="noindex,nofollow">\n' if PREVIEW else ""
    page = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{e(t["title"].format(a=", ".join(m["artists"][:3]), t=m["title"]))}</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}{path}">
<link rel="alternate" hreflang="es" href="{SITE}/es{path}">
<link rel="alternate" hreflang="x-default" href="{SITE}{path}">
<meta property="og:type" content="music.playlist">
<meta property="og:title" content="{e(arts)} | {e(m["title"])}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{thumb(m["id"])}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#140d0c">
<script type="application/ld+json">{jsonld(m, lang, url)}</script>
{P["umami"]}
{P["icons"]}
{P["fonts"]}
<link rel="stylesheet" href="/assets/base.css?v={V}">
{CSS}
</head>
<body class="mx">
{P["sprite"]}
{nav}
<main>
<div class="wrap mx-top">
<a class="mx-back" href="{px(lang)}/#best">← {t["back"]}</a>
<h1>{e(arts)}<span>{e(m["title"])}</span></h1>
<p class="intro">{e(desc)}</p>
{console(m, lang, page_link=False)}
</div>
<section><div class="wrap"><div class="mx-cta"><div><h2>{t["cta_h"]}</h2><p>{t["cta_p"]}</p></div><a class="btn wa big-wa" data-umami-event="WhatsApp booking" data-umami-event-from="Mix page" href="{e(wa)}" target="_blank" rel="noopener"><svg class="i"><use href="#whatsapp"/></svg><span>{t["wa"]}</span></a></div></div></section>
<section class="alt"><div class="wrap">
<p class="label">{t["more"]}</p>
<h2>{t["more_h"]}</h2>
<div class="cx-shelf">{"".join(card(x, lang) for x in rel)}</div>
</div></section>
</main>
{P["footer"][lang]}
{SCRIPTS}
<script>document.querySelectorAll(".lang a").forEach(x=>x.addEventListener("click",()=>{{try{{localStorage.setItem("tvk_lang",x.dataset.l)}}catch(_){{}}}}));document.getElementById("yr").textContent=new Date().getFullYear();</script>
{P["cf"]}
</body>
</html>
'''
    out = OUT / ("es" if lang == "es" else "") / "mixes" / m["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf8")


def sitemap(mixes):
    today = time.strftime("%Y-%m-%d")
    def u(path):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{p}{path}"/>' for l, p in (("en", ""), ("es", "/es"), ("x-default", "")))
        return "".join(f"  <url>\n    <loc>{SITE}{p}{path}</loc>\n    <lastmod>{today}</lastmod>{alt}\n  </url>\n" for p in ("", "/es"))
    body = u("/") + "".join(u(f'/mixes/{m["slug"]}/') for m in mixes)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + body + "</urlset>\n", encoding="utf8")


def main():
    mixes = load()
    P = parts()
    (ROOT / "assets/base.css").write_text(P["style"], encoding="utf8")
    keys = ("id", "slug", "side", "best", "artists", "title", "len", "tracks")
    data = [{k: m[k] for k in keys if k in m} for m in mixes]
    (ROOT / "assets/mixdata.js").write_text("// Written by build.py from data/. Do not edit by hand.\nwindow.TVK_MIXES=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf8")
    for lang in ("en", "es"):
        build_home(mixes, lang)
        for m in mixes:
            build_mix(m, mixes, lang, P)
    if not PREVIEW:
        sitemap(mixes)
    print(f"built {len(mixes)} mixes, {sum(len(m['tracks']) for m in mixes)} tracks ->", OUT)


main()
