# Nachtloipen Cup – Webseite

Code-Snippets und Assets für die Webseite des Nachtloipen Cup. Die Webseite selbst läuft auf [Clubdesk](https://www.clubdesk.com/) (Vereinsverwaltungs- und Homepage-Plattform); dieses Repo dient als Ablage für:

- HTML/CSS/JS-Snippets, die in Clubdesk's Custom-Code-Bereiche (z. B. Textbausteine, Header/Footer, individuelle Seiten) eingefügt werden
- Bilder und Logos, die auf der Webseite verwendet werden

## Struktur

```
src/
  header/       header.html (Quelle) + header-loader.html (in Clubdesk einfügen)
  mainpage/     mainpage-content.html (Quelle) + mainpage-content-loader.html (in Clubdesk einfügen)
  startliste/   startliste.js (Quelle, lädt Anmeldeliste live aus ClubDesk) + startliste-loader.html (in Clubdesk einfügen)
                + export_startliste_xlsx.py (lokaler Excel-Export, siehe unten)
exports/          Per Hand generierte Excel-Startlisten-Snapshots (siehe "Startliste als Excel exportieren")
Bilder/           Strecken-Bilder und Vereinslogo (PNG/TIFF/EPS)
Helvetialogo/      Sponsor-Logo "Helvetia" in verschiedenen Formaten (EPS, PNG, SVG)
```

## Hinweise

- Clubdesk bietet keine native Versionierung für Custom Code – Änderungen werden hier versioniert und danach manuell in Clubdesk eingefügt.
- Bilder sollten in der jeweils benötigten Auflösung/Format direkt aus diesem Repo in Clubdesk hochgeladen werden.

## Automatisches Nachladen aus dem Repo

Damit Änderungen an `src/header/header.html` / `src/mainpage/mainpage-content.html` nicht mehr manuell in Clubdesk kopiert werden müssen, gibt es pro Snippet einen kleinen "Loader":

- `src/header/header-loader.html` → einmalig in den Clubdesk-Header-Bereich einfügen
- `src/mainpage/mainpage-content-loader.html` → einmalig in die Inhaltsseite einfügen

Diese Loader bestehen nur aus einem leeren `<div>` + einem kurzen Script, das den eigentlichen Inhalt zur Laufzeit von [jsDelivr](https://www.jsdelivr.com/) (CDN für GitHub-Repos) lädt und einfügt:

```
https://cdn.jsdelivr.net/gh/mleibi/nachtloipencup-webseite@main/src/header/header.html
https://cdn.jsdelivr.net/gh/mleibi/nachtloipencup-webseite@main/src/mainpage/mainpage-content.html
```

Nach dem einmaligen Einfügen der Loader in Clubdesk reicht es, die Dateien unter `src/` hier im Repo zu ändern und nach `main` zu pushen – die Webseite zeigt danach automatisch den neuen Inhalt. Ein GitHub Action Workflow ([.github/workflows/purge-jsdelivr.yml](.github/workflows/purge-jsdelivr.yml)) leert bei jedem Push den jsDelivr-Cache, damit die Änderung sofort (statt erst nach bis zu 24h CDN-Cache) sichtbar wird.

## Provisorische Startliste

Die Seite zeigt für jedes Renndatum (Dropdown: ein Rennen oder "Alle Rennen") die **Provisorische Startliste** (siehe [STARTLISTE-REGELN.md](src/startliste/STARTLISTE-REGELN.md) für die genauen Regeln).

`src/startliste/startliste.js` lädt bei jedem Seitenaufruf live die öffentliche CSV-Exportdatei der ClubDesk-Anmeldetabelle ("Nachtloipencup Anmeldeliste 2026/27", via `fileservlet`-Link) und rendert daraus die Startliste. E-Mail-Adresse wird aus Datenschutzgründen nie angezeigt; "Erhalten am" wird nur intern zur Sortierung verwendet.

Jede Renn-Sektion zeigt oben die Anzahl angemeldeter Teilnehmer an. Jeweils **Mittwoch 19.00 Uhr vor dem Rennen** (1h nach dem offiziellen Anmeldeschluss 18.00 Uhr, siehe "📝 Anmeldung" weiter oben) wird die Startliste für dieses Renndatum eingefroren: spätere Anmeldungen werden nicht mehr berücksichtigt, Startnummern/-zeiten ändern sich also nicht mehr. Details siehe [STARTLISTE-REGELN.md](src/startliste/STARTLISTE-REGELN.md).

Die CSV-URL enthält ein von ClubDesk generiertes Signatur-Token. Falls ClubDesk das Dokument ersetzt/neu hochlädt, ändert sich dieses Token und muss in `startliste.js` (Variable `CSV_URL`) aktualisiert werden.

### Startliste als Excel exportieren

`src/startliste/export_startliste_xlsx.py` lädt dieselbe Live-CSV wie `startliste.js` und exportiert die Startliste eines einzelnen Rennens als `.xlsx` (gleiche Gruppierung/Sortierung/Reserveplätze wie auf der Webseite). Einmalig `pip3 install openpyxl`, danach z. B.:

```
python3 src/startliste/export_startliste_xlsx.py --list
python3 src/startliste/export_startliste_xlsx.py --race 2
```

`--race` akzeptiert den Index aus `--list` oder einen Substring des Renntitels. Ohne `--out` wird die Datei automatisch nach `exports/Startliste_<Renntitel>.xlsx` geschrieben und dort versioniert (z. B. als Snapshot kurz vor/nach Anmeldeschluss) – für einen abweichenden Pfad `--out` angeben. Details und weitere Optionen (`--csv-file`, …) siehe Docstring am Dateianfang.

## Lokale Test-Seite (kein produktiver Code)

`test/local-startliste.html` + `test/sample-anmeldeliste.csv` erlauben es, die Startlisten-Logik lokal mit echten (historischen) Beispieldaten zu überprüfen, ohne ClubDesk oder die Live-CSV anzufassen. Diese Dateien werden nirgends in Clubdesk eingefügt und sind nicht Teil der Loader-Kette.

Ausführen:

```
cd test
python3 -m http.server 8765
```

Danach `http://localhost:8765/local-startliste.html` im Browser öffnen (nicht direkt per `file://`, da `fetch()` der lokalen CSV sonst an CORS scheitert).

