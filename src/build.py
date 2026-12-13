#!/usr/bin/env python3
"""Baut die Website aus den Vorlagen.

Aufruf im Repo-Hauptordner:  python3 src/build.py
Braucht: pip install beautifulsoup4

Zwei Teile:
1. src/template.html  ->  /, /privat/, /lernen/, /schulen/, /gehackt/
   Blöcke tragen data-for="firma privat ..." = auf welchen Seiten sie erscheinen.
   Ein Block ohne data-for erscheint überall.
2. src/blog/<slug>.html  ->  /blog/ (Übersicht) und /blog/<slug>/ (Artikel)
   Jeder Artikel beginnt mit einem Kommentar-Kopf (title, date, desc, read, tag),
   darunter der Artikeltext als HTML. Neuer Artikel = neue Datei in src/blog/.
"""
import pathlib
import re
import html
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://jb-security.de/"

PAGES = {
    "firma": dict(
        dir="",
        title="Warum du einen Hacker brauchst — JB Security | Penetration Testing",
        desc="Penetration Testing für Unternehmen: Web-App, API, Onlineshop, Netzwerk und Active Directory. "
             "Von Hand geprüft, mit Bericht und konkreter Lösung. Mecklenburg-Vorpommern und remote.",
    ),
    "privat": dict(
        dir="privat/",
        title="IT-Sicherheit für Privatleute: Sicherheitscheck, Account-Check, Hilfe nach Hack — JB Security",
        desc="Sicherheitscheck zuhause, Account-Check und schnelle Hilfe, wenn du gehackt wurdest. "
             "Dazu ein Selbsttest: Wie leicht bist du zu hacken? Vor Ort in Mecklenburg-Vorpommern oder remote.",
    ),
    "lernen": dict(
        dir="lernen/",
        title="Werde selbst Hacker: Hacken lernen und IT-Nachhilfe — JB Security",
        desc="Hacken lernen im 1:1-Mentoring, Einstieg in Bug Bounty, Vorbereitung auf Security+ und IT-Nachhilfe "
             "für Schule und Ausbildung. Am Geld scheitert es nicht.",
    ),
    "schule": dict(
        dir="schulen/",
        title="Ein Hacker im Klassenzimmer: Schultalks zu KI und Cybersicherheit — JB Security",
        desc="Kostenlos und ehrenamtlich: Vorträge für Klassen, Fortbildung fürs Kollegium und Elternabende zu KI, Phishing und Sicherheit im Netz. "
             "In Mecklenburg-Vorpommern.",
    ),
    "gehackt": dict(
        dir="gehackt/",
        title="Gehackt? Erst atmen. Fünf Sofort-Schritte und kostenlose Soforthilfe — JB Security",
        desc="Account gekapert, auf Phishing geklickt, Betrüger am Telefon? Fünf Schritte für die ersten Minuten "
             "und direkte Hilfe per Anruf oder WhatsApp. Die Soforthilfe ist aktuell kostenlos.",
    ),
}


def build(aud, page):
    soup = BeautifulSoup((ROOT / "src" / "template.html").read_text(encoding="utf-8"), "html.parser")
    depth = "../" if page["dir"] else ""

    for el in soup.select("[data-for]"):
        if el.decomposed:
            continue
        if aud in el["data-for"].split():
            del el["data-for"]
        else:
            el.decompose()

    for a in soup.select(".seg a"):
        target = PAGES[a["data-set"]]["dir"]
        a["href"] = (depth + target) or "./"
        if a["data-set"] == aud:
            a["aria-current"] = "page"
        del a["data-set"]

    if depth:
        for el in soup.select("[href], [src]"):
            attr = "href" if el.has_attr("href") else "src"
            v = el[attr]
            if v.startswith(("assets/", "impressum.html", "datenschutz.html", "gehackt/", "blog/")):
                el[attr] = depth + v
            elif v == "./" and "logo" in el.get("class", []):
                el[attr] = depth
    else:
        soup.html["data-root"] = "1"

    url = BASE + page["dir"]
    soup.title.string = page["title"]
    soup.find("meta", attrs={"name": "description"})["content"] = page["desc"]
    soup.find("link", rel="canonical")["href"] = url
    soup.find("meta", property="og:title")["content"] = page["title"]
    soup.find("meta", property="og:description")["content"] = page["desc"]
    soup.find("meta", property="og:url")["content"] = url

    out = ROOT / page["dir"] / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(str(soup), encoding="utf-8")
    print("gebaut:", out.relative_to(ROOT))


# ----------------------------------------------------------------------------
# Blog
# ----------------------------------------------------------------------------
BLOG_CSS = """
:root{--bg:#0d0e10;--surface:#14161a;--ink:#ecebe7;--dim:#a8a7a1;--mute:#85847e;--accent:#c9a878;--accent-ink:#17130c;--line:rgba(236,235,231,.10);--line2:rgba(236,235,231,.18);--serif:"Instrument Serif","Iowan Old Style",Georgia,serif;--sans:"Manrope",-apple-system,"Segoe UI",Roboto,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:16px;line-height:1.7;-webkit-font-smoothing:antialiased}
a{color:inherit}
::selection{background:var(--accent);color:var(--accent-ink)}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:2px}
.wrap{max-width:720px;margin:0 auto;padding:0 22px}
.bar{position:sticky;top:0;z-index:20;background:rgba(13,14,16,.86);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.bar .in{max-width:1080px;margin:0 auto;padding:0 22px;height:68px;display:flex;align-items:center;justify-content:space-between;gap:16px}
.logo{font-family:var(--serif);font-size:24px;text-decoration:none;white-space:nowrap}
.logo em{font-style:italic;color:var(--accent)}
.bar nav{display:flex;align-items:center;gap:18px;font-size:14px;font-weight:500;color:var(--dim)}
.bar nav a{text-decoration:none}
.bar nav a:hover{color:var(--ink)}
.sos{color:var(--accent)!important;border:1px solid rgba(201,168,120,.5);padding:8px 14px;border-radius:999px;white-space:nowrap}
.sos:hover{background:var(--accent);color:var(--accent-ink)!important}
main{padding:64px 0 88px}
.kicker{font-size:12px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:var(--accent)}
.blog-h1{font-family:var(--serif);font-weight:400;font-size:clamp(38px,6vw,60px);line-height:1.04;letter-spacing:-.01em;margin:14px 0 18px;text-wrap:balance}
.intro{color:var(--dim);font-size:18px;max-width:600px}
/* list */
.posts{list-style:none;margin-top:40px;border-top:1px solid var(--line)}
.posts li{border-bottom:1px solid var(--line)}
.posts a{display:block;text-decoration:none;padding:28px 0;transition:padding-left .2s}
.posts a:hover{padding-left:10px}
.posts .meta{font-size:13px;color:var(--mute);display:flex;gap:14px;flex-wrap:wrap}
.posts .tag{color:var(--accent)}
.posts h2{font-family:var(--serif);font-weight:400;font-size:28px;line-height:1.15;margin:10px 0 8px}
.posts p{color:var(--dim);font-size:15px;max-width:620px}
.posts .more{display:inline-block;margin-top:12px;font-size:14px;font-weight:600;color:var(--accent)}
/* article */
article .meta{font-size:13px;color:var(--mute);display:flex;gap:14px;flex-wrap:wrap;margin-bottom:8px}
article .meta .tag{color:var(--accent)}
article .lead{font-size:20px;line-height:1.5;color:var(--ink);margin:22px 0 8px}
article h2{font-family:var(--serif);font-weight:400;font-size:30px;line-height:1.15;margin:40px 0 14px}
article p{color:var(--dim);margin-top:14px}
article p a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
article ul{margin:16px 0;padding-left:22px;color:var(--dim)}
article li{margin-top:10px;padding-left:4px}
article li strong{color:var(--ink);font-weight:600}
article ul::marker,article li::marker{color:var(--accent)}
article strong{color:var(--ink);font-weight:600}
article blockquote{margin:32px 0;padding:24px 26px;background:var(--surface);border:1px solid rgba(201,168,120,.4);border-radius:14px}
article blockquote p{color:var(--dim);margin:0}
article blockquote strong{color:var(--accent)}
.src-note{font-size:13px;color:var(--mute);margin-top:36px;padding-top:20px;border-top:1px solid var(--line)}
.backlink{display:inline-block;margin-bottom:8px;font-size:14px;font-weight:600;color:var(--accent);text-decoration:none}
.cta-box{margin-top:48px;padding:32px;border:1px solid var(--line2);border-radius:14px;background:var(--surface)}
.cta-box .t{font-family:var(--serif);font-size:26px;line-height:1.15}
.cta-box p{margin-top:8px}
.cta-box .row{display:flex;flex-wrap:wrap;gap:12px;margin-top:20px}
.btn{display:inline-flex;align-items:center;gap:8px;font:600 15px var(--sans);padding:13px 22px;border-radius:999px;text-decoration:none;border:1px solid transparent;transition:transform .2s,background .2s,border-color .2s}
.btn.p{background:var(--accent);color:var(--accent-ink)}
.btn.p:hover{transform:translateY(-1px)}
.btn.s{border-color:var(--line2);color:var(--ink)}
.btn.s:hover{border-color:var(--accent)}
footer{border-top:1px solid var(--line);padding:32px 0 40px;font-size:13px;color:var(--mute)}
footer .in{max-width:1080px;margin:0 auto;padding:0 22px;display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between}
footer a{text-decoration:none}footer a:hover{color:var(--ink)}
@media(prefers-reduced-motion:reduce){*{transition:none!important}html{scroll-behavior:auto}}
"""

MONTHS = {1:"Januar",2:"Februar",3:"März",4:"April",5:"Mai",6:"Juni",7:"Juli",
          8:"August",9:"September",10:"Oktober",11:"November",12:"Dezember"}


def de_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)}. {MONTHS[int(m)]} {y}"


def parse_post(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->(.*)", text, re.S)
    meta = {}
    for line in m.group(1).strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["slug"] = path.stem
    meta["body"] = m.group(2).strip()
    return meta


def blog_head(title, desc, canonical, depth):
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#0d0e10">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}assets/og.png">
<link rel="preconnect" href="https://fonts.bunny.net">
<link href="https://fonts.bunny.net/css?family=instrument-serif:400,400i|manrope:400,500,600,700&display=swap" rel="stylesheet">
<style>{BLOG_CSS}</style>
</head>
<body>
<header class="bar"><div class="in">
  <a class="logo" href="{depth}" aria-label="JB Security, Startseite">JB <em>Security</em></a>
  <nav>
    <a href="{depth}blog/">Blog</a>
    <a href="{depth}#kontakt">Kontakt</a>
    <a class="sos" href="{depth}gehackt/">Gehackt?</a>
  </nav>
</div></header>
<main><div class="wrap">"""


BLOG_FOOT = f"""</div></main>
<footer><div class="in">
  <span>JB Security · Josef Roland Basner</span>
  <span><a href="{{depth}}">Home</a> · <a href="{{depth}}blog/">Blog</a> · <a href="{{depth}}impressum.html">Impressum</a> · <a href="{{depth}}datenschutz.html">Datenschutz</a> · © 2026</span>
</div></footer>
</body>
</html>
"""


def build_blog():
    bdir = ROOT / "src" / "blog"
    # Nach Datum absteigend; bei gleichem Datum nach Slug (deterministisch)
    posts = sorted((parse_post(p) for p in bdir.glob("*.html")),
                   key=lambda m: (m["date"], m["slug"]), reverse=True)
    urls = ["blog/"]

    # Übersicht
    items = ""
    for p in posts:
        items += (
            f'<li><a href="{p["slug"]}/">'
            f'<div class="meta"><span class="tag">{html.escape(p.get("tag",""))}</span>'
            f'<span>{de_date(p["date"])}</span><span>{html.escape(p.get("read","") )} Min.</span></div>'
            f'<h2>{html.escape(p["title"])}</h2>'
            f'<p>{html.escape(p["desc"])}</p>'
            f'<span class="more">Lesen →</span></a></li>\n'
        )
    body = (
        '<p class="kicker">Blog</p>'
        '<h1 class="blog-h1">Notizen aus der Praxis.</h1>'
        '<p class="intro">Was mir bei der Arbeit begegnet, in verständlich. '
        'Über Angriffe, KI-Sicherheit und die Fehler, die am Ende teuer werden.</p>'
        '<a href="../2026/" style="display:block;margin:4px 0 30px;padding:22px 24px;border:1px solid rgba(201,168,120,.45);'
        'border-radius:14px;background:linear-gradient(135deg,rgba(201,168,120,.12),rgba(201,168,120,.02));text-decoration:none">'
        '<span style="font-size:11px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--accent)">Neu · Jahresrückblick</span>'
        '<span style="display:block;font-family:var(--serif);font-size:28px;line-height:1.1;margin-top:8px">'
        '2026 — das Jahr aus Sicht eines Hackers</span>'
        '<span style="display:block;color:var(--dim);font-size:15px;margin-top:6px">'
        'Die Zahlen, die Angriffe und was dahintersteckt. Zum Durchscrollen. →</span></a>'
        f'<ul class="posts">{items}</ul>'
    )
    out = ROOT / "blog" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(
        blog_head("Blog — JB Security", "Notizen aus der Praxis: Angriffe, KI-Sicherheit und die Fehler, die teuer werden. Von Josef Basner.", BASE + "blog/", "../")
        + body + BLOG_FOOT.replace("{depth}", "../"),
        encoding="utf-8")
    print("gebaut:", out.relative_to(ROOT))

    # Artikel
    cta = (
        '<div class="cta-box"><div class="t">Lieber ich als jemand anderes.</div>'
        '<p>Ob Firma oder privat: Wenn du wissen willst, wo bei dir die Tür offen steht, '
        'melde dich. Vertraulich, Preise auf Anfrage.</p>'
        '<div class="row"><a class="btn p" href="../../#kontakt">Kontakt</a>'
        '<a class="btn s" href="../../gehackt/">Gerade gehackt?</a></div></div>'
    )
    for p in posts:
        art = (
            f'<article><a class="backlink" href="../">← Alle Artikel</a>'
            f'<div class="meta"><span class="tag">{html.escape(p.get("tag",""))}</span>'
            f'<span>{de_date(p["date"])}</span><span>{html.escape(p.get("read",""))} Min. Lesezeit</span></div>'
            f'<h1 class="blog-h1">{html.escape(p["title"])}</h1>'
            f'{p["body"]}{cta}</article>'
        )
        out = ROOT / "blog" / p["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            blog_head(p["title"] + " — JB Security", p["desc"], BASE + "blog/" + p["slug"] + "/", "../../")
            + art + BLOG_FOOT.replace("{depth}", "../../"),
            encoding="utf-8")
        print("gebaut:", out.relative_to(ROOT))
        urls.append(f"blog/{p['slug']}/")
    return urls


# ----------------------------------------------------------------------------
for aud, page in PAGES.items():
    build(aud, page)
blog_urls = build_blog()

all_urls = [p["dir"] for p in PAGES.values()] + blog_urls + ["2026/"]
sm = "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in all_urls)
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + sm + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
print("gebaut: sitemap.xml, robots.txt")
