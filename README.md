# [JB] Security

Penetration Testing für Firmen & Privatleute — „Warum du einen Hacker brauchst"

Angebotsseite für **[JB] Security** — Inh. Josef Roland Basner.

Live: <https://jb-security.de/>

## Aufbau

Fünf Seiten aus einer Vorlage:

- `/` Firmen · `/privat/` Privatleute · `/lernen/` Hacken lernen & Nachhilfe · `/schulen/` Schultalks · `/gehackt/` Notfall-Seite
- **Geändert wird nur `src/template.html`.** Die `index.html`-Dateien werden daraus erzeugt, nicht von Hand bearbeiten.
- `data-for="firma privat"` an einem Block legt fest, auf welchen Seiten er erscheint. Ohne `data-for`: überall.

Nach jeder Änderung:

```
pip install beautifulsoup4   # einmalig
python3 src/build.py
```

Das schreibt auch `sitemap.xml` und `robots.txt`. Seitentitel und Beschreibungen stehen oben in `src/build.py`.

- `assets/josef.webp` freigestelltes Porträt, `assets/og.png` Vorschaubild beim Teilen
- `impressum.html` / `datenschutz.html` nutzen noch `styles.css` (alter Look)
- Schriften über Bunny Fonts, Kontakt über `mailto:`, Telefon und WhatsApp-Link, kein Backend

## Lokal ansehen

```
python3 -m http.server 8000
```

## Deployment

Push auf `main` → GitHub Pages liefert aus dem Hauptordner aus.

## Backup

Die alte Bewerbungsseite liegt im Branch `backup-2026-12-03`.
