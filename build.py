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
        n_mix="Mixes", n_music="Music", n_about="About", n_book="Book",
        more_home="More <b>mixes</b>", all_n="All {n} mixes",
        hub_title="Afro House & Melodic Techno DJ Mixes with Tracklists | DJ TVK",
        hub_meta="{n} DJ mixes by TVK with full tracklists and timestamps. Afro house and melodic house for sunset, melodic house and techno for after dark.",
        hub_h1="Afro house and melodic techno <b>DJ mixes</b>",
        hub_p="{n} mixes, each with its full tracklist. Afro house and melodic house for sunset. Melodic house and techno for after dark. Pick one and press play.",
        f_all="All", f_len="Length", f_tracks="Tracks", f_mood="Mood",
        about_l="About this mix", about_h="What you <b>will hear</b>",
        open="It opens with {t1} by {a1} and closes with {t2} by {a2}.",
        fit={"sun": ["This is the sound for beach clubs and rooftops, from the last hour of sun into the first hour of night.",
                     "It fits a beach bar, a rooftop or a pool party where people want to move without being pushed.",
                     "It fits sunset sessions, beach clubs and private villa parties."],
             "night": ["This is the sound for club nights and late events, when the room wants more drive.",
                       "It fits a club night, a festival slot or a brand night that needs energy from the first track.",
                       "It fits club nights, open air events and warm-ups that need to build."]},
        mo_l="Moments to hear", mo_h="Jump <b>straight in</b>",
        art_l="Artists in this mix", art_h="{n} artists, <b>one hour</b>", art_h2="{n} artists, <b>one set</b>",
        prev="Previous mix", next="Next mix",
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
        n_mix="Sesiones", n_music="Música", n_about="Sobre TVK", n_book="Contratar",
        more_home="Más <b>sesiones</b>", all_n="Las {n} sesiones",
        hub_title="Sesiones de Afro House y Melodic Techno con tracklist | DJ TVK",
        hub_meta="{n} sesiones de DJ TVK con tracklist completo y tiempos. Afro house y melodic house para el atardecer, melodic house y techno para la noche.",
        hub_h1="Sesiones de afro house <b>y melodic techno</b>",
        hub_p="{n} sesiones, cada una con su tracklist completo. Afro house y melodic house para el atardecer. Melodic house y techno para la noche. Elige una y dale al play.",
        f_all="Todas", f_len="Duración", f_tracks="Temas", f_mood="Momento",
        about_l="Sobre esta sesión", about_h="Lo que <b>vas a escuchar</b>",
        open="Abre con {t1} de {a1} y cierra con {t2} de {a2}.",
        fit={"sun": ["Es el sonido para beach clubs y rooftops, de la última hora de sol a la primera hora de la noche.",
                     "Encaja en un chiringuito, un rooftop o una pool party donde la gente quiere moverse sin que la empujen.",
                     "Encaja en sunset sessions, beach clubs y fiestas privadas en villas."],
             "night": ["Es el sonido para noches de club y eventos de madrugada, cuando la pista pide más fuerza.",
                       "Encaja en una noche de club, un festival o un evento de marca que necesita energía desde el primer tema.",
                       "Encaja en noches de club, eventos open air y warm-ups que tienen que ir creciendo."]},
        mo_l="Momentos para escuchar", mo_h="Salta <b>directo</b>",
        art_l="Artistas en esta sesión", art_h="{n} artistas, <b>una hora</b>", art_h2="{n} artistas, <b>una sesión</b>",
        prev="Sesión anterior", next="Sesión siguiente",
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
    rest = [m for m in mixes if m is not first]
    night = sorted([m for m in rest if m["side"] == "night"], key=lambda m: not m.get("best"))
    sun = [m for m in rest if m["side"] == "sun"]
    row = [x for pair in zip(night, sun) for x in pair][:6]
    return f'''<!--MIXES-->
<section id="best" class="alt"><span id="mixes"></span><div class="wrap">
<p class="label">{t["label"]}</p>
<h2>{t["h2"].format(n=len(mixes))}</h2>
<p class="intro">{t["intro"]}</p>
{console(first, lang)}
<div class="cx-bar"><h3>{t["more_home"]}</h3></div>
<div class="cx-shelf">{"".join(card(m, lang) for m in row)}</div>
<div class="row cx-all"><a class="btn p" data-umami-event="All mixes" href="{px(lang)}/mixes/">{t["all_n"].format(n=len(mixes))} →</a></div>
</div></section>
<!--/MIXES-->

'''


SCRIPTS = f'<script src="/assets/mixdata.js?v={V}"></script>\n<script src="/assets/console.js?v={V}"></script>\n<script src="/assets/nav.js?v={V}"></script>'


def nav(lang, en_url, es_url, on=""):
    t = TXT[lang]
    h = px(lang)
    langs = (f'<div class="lang"><a href="{en_url}" hreflang="en" data-l="en"{" class=\"on\"" if lang == "en" else ""} data-umami-event="Language" data-umami-event-lang="EN">EN</a>'
             f'<a href="{es_url}" hreflang="es" data-l="es"{" class=\"on\"" if lang == "es" else ""} data-umami-event="Language" data-umami-event-lang="ES">ES</a></div>')
    links = [("mix", f"{h}/mixes/", t["n_mix"], ""), ("music", f"{h}/#music", t["n_music"], "x"), ("about", f"{h}/#about", t["n_about"], "x"), ("book", f"{h}/#book", t["n_book"], "bk")]
    cls = lambda k, c: (" class=\"" + " ".join(x for x in (c, "on" if k == on else "") if x) + "\"") if (c or k == on) else ""
    bar = "".join(f'<a href="{u}"{cls(k, c)} data-umami-event="Menu" data-umami-event-item="{k}">{n}</a>' for k, u, n, c in links)
    drop = "".join(f'<a href="{u}">{n}</a>' for k, u, n, c in links)
    return (f'<nav class="nav tnav"><a class="logo" href="{h}/" aria-label="TVK"><img src="/assets/logo-sm.webp" width="150" height="103" alt="TVK"></a>'
            f'<div class="r"><div class="menu">{bar}</div>{langs}<button class="burger" aria-label="Menu" aria-expanded="false"><i></i><i></i><i></i></button></div>'
            f'<div class="tdrop">{drop}{langs}</div></nav>')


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
    h, n = re.subn(r'<script src="/(?:mixes\.js|assets/mixdata\.js)\?v=\d+"></script>(\s*<script src="/assets/(?:console|nav)\.js\?v=\d+"></script>)*', lambda _: SCRIPTS, h)
    nv = nav(lang, BASE + "/", BASE + "/es/")
    h, k = re.subn(r'<nav class="nav[^"]*">.*?</nav>', lambda _: nv, h, count=1, flags=re.S)
    assert k == 1, "nav not found"
    assert n == 1, "script tag not found"
    h = re.sub(r'<link rel="stylesheet" href="/assets/mix\.css\?v=\d+">\n?', "", h)
    h = h.replace("</head>", CSS + "\n</head>", 1)
    if PREVIEW:
        h = h.replace("<title>", '<meta name="robots" content="noindex,nofollow">\n<title>', 1)
        h = RE_UMAMI.sub("", h); h = RE_CF.sub("", h)
        h = h.replace('location.replace("/es/"', f'location.replace("{BASE}/es/"')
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


def head(lang, title, meta, path, og_image, og_type, ld, P):
    robots = '<meta name="robots" content="noindex,nofollow">\n' if PREVIEW else ""
    url = SITE + ("/es" if lang == "es" else "") + path
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{e(title)}</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}{path}">
<link rel="alternate" hreflang="es" href="{SITE}/es{path}">
<link rel="alternate" hreflang="x-default" href="{SITE}{path}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(meta)}">
<meta property="og:image" content="{og_image}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#140d0c">
<script type="application/ld+json">{ld}</script>
{P["umami"]}
{P["icons"]}
{P["fonts"]}
<link rel="stylesheet" href="/assets/base.css?v={V}">
{CSS}
</head>"""


def tail_html(lang, P):
    return f"""{P["footer"][lang]}
{SCRIPTS}
<script>document.querySelectorAll(".lang a").forEach(x=>x.addEventListener("click",()=>{{try{{localStorage.setItem("tvk_lang",x.dataset.l)}}catch(_){{}}}}));document.getElementById("yr").textContent=new Date().getFullYear();</script>
{P["cf"]}
</body>
</html>
"""


def cta(lang, src):
    t = TXT[lang]
    wa = f"https://wa.me/{WA}?text=" + __import__("urllib.parse").parse.quote(t["wa_text"])
    return (f'<section><div class="wrap"><div class="mx-cta"><div><h2>{t["cta_h"]}</h2><p>{t["cta_p"]}</p></div>'
            f'<a class="btn wa big-wa" data-umami-event="WhatsApp booking" data-umami-event-from="{src}" href="{e(wa)}" target="_blank" rel="noopener">'
            f'<svg class="i"><use href="#whatsapp"/></svg><span>{t["wa"]}</span></a></div></div></section>')


def artists_of(m):
    seen, out = set(), []
    for _, a, _n in m["tracks"]:
        for x in a.split(", "):
            x = x.strip()
            if x and x.lower() not in seen:
                seen.add(x.lower()); out.append(x)
    return out


def build_mix(m, mixes, lang, P):
    t = TXT[lang]
    desc = m["desc_es"] if lang == "es" else m["desc"]
    arts = ", ".join(m["artists"])
    tr = m["tracks"]
    path = f'/mixes/{m["slug"]}/'
    url = SITE + ("/es" if lang == "es" else "") + path
    meta = t["meta"].format(n=len(tr), d=dur(m["len"]), desc=desc)
    if len(meta) > 160:
        meta = meta[:157].rsplit(" ", 1)[0] + "..."
    i = mixes.index(m)
    same = [x for x in mixes if x["side"] == m["side"]]
    j = same.index(m)
    rel = [same[(j + k) % len(same)] for k in range(1, 5)]
    pv, nx = mixes[i - 1], mixes[(i + 1) % len(mixes)]
    opening = t["open"].format(t1=tr[0][2], a1=tr[0][1], t2=tr[-1][2], a2=tr[-1][1])
    fit = t["fit"][m["side"]][j % 3]
    moments = "".join(f'<li><button data-jump="{tr[k][0]}"><time>{fmt(tr[k][0])}</time><span>{e(tr[k][2])}<em>{e(tr[k][1])}</em></span><i></i></button></li>' for k in m["moments"])
    al = artists_of(m)
    art_h = (t["art_h"] if 3300 <= m["len"] <= 3900 else t["art_h2"]).format(n=len(al))
    mood = t["sun"] if m["side"] == "sun" else t["night"]
    title = t["title"].format(a=", ".join(m["artists"][:3]), t=m["title"])
    page = head(lang, title, meta, path, thumb(m["id"]), "music.playlist", jsonld(m, lang, url), P) + f"""
<body class="mx" data-side="{m["side"]}">
{P["sprite"]}
{nav(lang, BASE + path, BASE + "/es" + path, on="mix")}
<main>
<div class="wrap mx-top">
<a class="mx-back" href="{px(lang)}/mixes/">← {t["back"]}</a>
<h1>{e(arts)}<span>{e(m["title"])}</span></h1>
<div class="mx-facts"><span>{t["f_len"]} <b>{dur(m["len"])}</b></span><span>{t["f_tracks"]} <b>{len(tr)}</b></span><span>{t["f_mood"]} <b>{mood}</b></span></div>
{console(m, lang, page_link=False)}
</div>
<section><div class="wrap mx-two">
<div class="mx-about"><p class="label">{t["about_l"]}</p><h2>{t["about_h"]}</h2><p>{e(desc)}</p><p>{e(opening)} {e(fit)}</p></div>
<div><p class="label">{t["mo_l"]}</p><h2>{t["mo_h"]}</h2><ol class="mx-mo">{moments}</ol></div>
</div></section>
<section class="alt"><div class="wrap">
<p class="label">{t["art_l"]}</p>
<h2>{art_h}</h2>
<div class="mx-art">{"".join(f"<span>{e(x)}</span>" for x in al)}</div>
</div></section>
{cta(lang, "Mix page")}
<section class="alt"><div class="wrap">
<p class="label">{t["more"]}</p>
<h2>{t["more_h"]}</h2>
<div class="cx-shelf">{"".join(card(x, lang) for x in rel)}</div>
<div class="mx-pn"><a href="{px(lang)}/mixes/{pv["slug"]}/"><small>← {t["prev"]}</small>{e(", ".join(pv["artists"][:2]))}</a><a href="{px(lang)}/mixes/{nx["slug"]}/"><small>{t["next"]} →</small>{e(", ".join(nx["artists"][:2]))}</a></div>
</div></section>
</main>
""" + tail_html(lang, P)
    out = OUT / ("es" if lang == "es" else "") / "mixes" / m["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf8")


def build_hub(mixes, lang, P):
    t = TXT[lang]
    n = len(mixes)
    path = "/mixes/"
    url = SITE + ("/es" if lang == "es" else "") + path
    order = sorted(mixes, key=lambda m: not m.get("best"))
    ld = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": t["hub_title"], "numberOfItems": n,
                     "itemListElement": [{"@type": "ListItem", "position": k + 1, "url": url + m["slug"] + "/", "name": ", ".join(m["artists"]) + " | " + m["title"]} for k, m in enumerate(order)]}, ensure_ascii=False)
    cnt = {s: sum(1 for m in mixes if m["side"] == s) for s in ("sun", "night")}
    page = head(lang, t["hub_title"], t["hub_meta"].format(n=n), path, SITE + "/assets/og-v2.jpg", "website", ld, P) + f"""
<body class="mx">
{P["sprite"]}
{nav(lang, BASE + path, BASE + "/es" + path, on="mix")}
<main>
<div class="wrap hub-top">
<p class="label">{t["label"]}</p>
<h1>{t["hub_h1"]}</h1>
<p class="intro">{t["hub_p"].format(n=n)}</p>
<div class="tabs" role="tablist" id="hubtabs">
<button class="tab on" data-p="all" role="tab"><span>{t["f_all"]}</span><small>{n}</small></button>
<button class="tab" data-p="sun" role="tab" data-umami-event="Mood tab" data-umami-event-tab="Sunset"><span>{t["sun"]}</span><small>{t["sun_s"]} · {cnt["sun"]}</small></button>
<button class="tab night" data-p="night" role="tab" data-umami-event="Mood tab" data-umami-event-tab="After dark"><span>{t["night"]}</span><small>{t["night_s"]} · {cnt["night"]}</small></button>
</div>
<div class="hub-grid" id="hub">{"".join(card(m, lang) for m in order)}</div>
</div>
{cta(lang, "Mixes page")}
</main>
<script>(function(){{var T=document.querySelectorAll("#hubtabs .tab"),C=document.querySelectorAll("#hub .cx-card");T.forEach(function(b){{b.onclick=function(){{var p=b.dataset.p;T.forEach(function(x){{x.classList.toggle("on",x===b)}});C.forEach(function(c){{c.hidden=p!=="all"&&c.dataset.side!==p}})}}}})}})();</script>
""" + tail_html(lang, P)
    out = OUT / ("es" if lang == "es" else "") / "mixes" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf8")


def sitemap(mixes):
    today = time.strftime("%Y-%m-%d")
    def u(path):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{p}{path}"/>' for l, p in (("en", ""), ("es", "/es"), ("x-default", "")))
        return "".join(f"  <url>\n    <loc>{SITE}{p}{path}</loc>\n    <lastmod>{today}</lastmod>{alt}\n  </url>\n" for p in ("", "/es"))
    body = u("/") + u("/mixes/") + "".join(u(f'/mixes/{m["slug"]}/') for m in mixes)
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
        build_hub(mixes, lang, P)
        for m in mixes:
            build_mix(m, mixes, lang, P)
    if not PREVIEW:
        sitemap(mixes)
    print(f"built {len(mixes)} mixes, {sum(len(m['tracks']) for m in mixes)} tracks ->", OUT)


main()
