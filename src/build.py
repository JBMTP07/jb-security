#!/usr/bin/env python3
"""Baut aus src/template.html die Seiten: /, /privat/, /lernen/, /schulen/, /gehackt/.

Aufruf im Repo-Hauptordner:  python3 src/build.py
Braucht: pip install beautifulsoup4

Im Template markiert data-for="firma privat" usw., für wen ein Block gedacht ist.
Blöcke ohne data-for erscheinen auf allen Seiten.
"""
import pathlib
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

    # Blöcke für andere Zielgruppen entfernen
    for el in soup.select("[data-for]"):
        if el.decomposed:  # steckte in einem schon entfernten Block
            continue
        if aud in el["data-for"].split():
            del el["data-for"]
        else:
            el.decompose()

    # Umschalter: aktive Seite markieren, Links relativ setzen
    for a in soup.select(".seg a"):  # die Notfallseite steht nicht im Umschalter
        target = PAGES[a["data-set"]]["dir"]
        a["href"] = (depth + target) or "./"
        if a["data-set"] == aud:
            a["aria-current"] = "page"
        del a["data-set"]

    # Relative Pfade für Unterordner anpassen
    if depth:
        for el in soup.select("[href], [src]"):
            attr = "href" if el.has_attr("href") else "src"
            v = el[attr]
            if v.startswith(("assets/", "impressum.html", "datenschutz.html", "gehackt/")):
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


for aud, page in PAGES.items():
    build(aud, page)

urls = "".join(f"  <url><loc>{BASE}{p['dir']}</loc></url>\n" for p in PAGES.values())
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + urls + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
print("gebaut: sitemap.xml, robots.txt")
