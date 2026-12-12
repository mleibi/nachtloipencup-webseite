#!/usr/bin/env python3
"""Exportiert eine provisorische Startliste (siehe STARTLISTE-REGELN.md) als Excel-Datei.

Repliziert exakt die Gruppierungs-/Sortier-/Zeitberechnungslogik aus startliste.js
(CATEGORY_ORDER, RACE_DATE_WAVE_TIMES, Reserve-Startplaetze, Massenstart vs. Einzelstart),
damit der Export mit der auf der Webseite angezeigten Startliste uebereinstimmt.

Voraussetzung: `pip3 install openpyxl` (einmalig, nicht Teil eines Projekt-Requirements-Files,
da dieses Repo keinen Build-/Package-Prozess hat, siehe AGENTS.md).

Verwendung:
    python3 export_startliste_xlsx.py --list
        Listet alle Renndaten aus der CSV mit Index auf, ohne zu exportieren.

    python3 export_startliste_xlsx.py --race 1
        Exportiert das erste Rennen (Index wie bei --list) als .xlsx nach exports/
        im Repo-Root (Dateiname wird automatisch aus dem Renn-Titel abgeleitet).

    python3 export_startliste_xlsx.py --race "21. Januar" --out startliste_klosters.xlsx
        --race akzeptiert alternativ einen Substring des Spaltentitels. --out überschreibt
        den Standard-Zielordner (exports/) und/oder -Dateinamen.

    python3 export_startliste_xlsx.py --race 2 --csv-file ../../test/sample-anmeldeliste.csv
        Exportiert aus einer lokalen CSV-Datei statt der Live-ClubDesk-URL (z.B. zum Testen).

Hinweis: Die Standard-CSV-URL enthaelt dasselbe ClubDesk-Signatur-Token wie CSV_URL in
startliste.js. Wird das Dokument in ClubDesk ersetzt/neu hochgeladen, aendert sich das
Token - dann hier UND in startliste.js aktualisieren.
"""
import argparse
import csv
import io
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

REPO_ROOT = Path(__file__).resolve().parents[2]
EXPORTS_DIR = REPO_ROOT / "exports"

CSV_URL = "https://www.scdavos.ch/clubdesk/fileservlet?type=file&id=1000725&s=djEtUMoXkZ5uJrzAp4eg4XLLUlNaIs5Ot-PC2f5jzi7lhI0="

# Kategorie-Reihenfolge & Wellen-Zuordnung, siehe STARTLISTE-REGELN.md / startliste.js.
CATEGORY_ORDER = [
    ("U10 Mädchen (2017/18)", 0),
    ("U10 Knaben (2017/18)", 0),
    ("U12 Mädchen (2015/16)", 0),
    ("U12 Knaben (2015/16)", 0),
    ("U14 Mädchen (2013/14)", 1),
    ("U14 Knaben (2013/14)", 1),
    ("U16 Mädchen (2011/12)", 1),
    ("U16 Knaben (2011/12)", 1),
    ("Juniorinnen Frauen (2007/08/09/10)", 1),
    ("Frauen (ab Jg. 2006)", 1),
    ("Frauen (ab Jg. 2006)", 1),
    ("Junior Männer (2007/08/09/10)", 2),
    ("Männer (ab Jg. 2006)", 2),
    ("Fun (offen für alle)", 2),
]

# Wellen-Startzeiten je Renndatum. "prefix" wird gegen den Anfang des CSV-Spaltentitels geprueft.
RACE_DATE_WAVE_TIMES = [
    ("10. Dezember 2026", ["18:30:00", "18:45:00", "19:05:00"]),
    ("21. Januar 2027", ["18:30:00", "18:45:00", "19:05:00"]),
    ("18. Februar 2027", ["18:30:00", "18:45:00", "19:05:00"]),
    ("25. März 2027", ["18:00:00", "18:15:00", "18:35:00"]),
]
DEFAULT_WAVE_TIMES = ["18:30:00", "18:45:00", "19:05:00"]

SLOT_SECONDS = 20
RESERVE_SLOTS_BETWEEN_CATEGORIES = 2
FIXED_COLUMNS = {"Vorname", "Nachname", "Erhalten am", "Jahrgang", "Skiclub", "E-Mail", "Kategorie"}


def wave_times_for(header):
    for prefix, times in RACE_DATE_WAVE_TIMES:
        if header.startswith(prefix):
            return times
    print(f"Warnung: keine Wellen-Startzeiten konfiguriert fuer '{header}' - verwende Standardzeiten.",
          file=sys.stderr)
    return DEFAULT_WAVE_TIMES


def parse_erhalten_am(s):
    s = (s or "").strip()
    try:
        return datetime.strptime(s, "%d.%m.%Y %H:%M:%S")
    except ValueError:
        return datetime.max


def add_seconds(hms, seconds):
    h, m, s = (int(x) for x in hms.split(":"))
    total = (h * 3600 + m * 60 + s + seconds) % (24 * 3600)
    return f"{total // 3600:02d}:{(total % 3600) // 60:02d}:{total % 60:02d}"


def fetch_csv_text(csv_url, csv_file, encoding):
    if csv_file:
        with open(csv_file, "rb") as f:
            raw = f.read()
        # Lokale Testdateien (z.B. test/sample-anmeldeliste.csv) sind UTF-8.
        default_encoding = "utf-8"
    else:
        with urllib.request.urlopen(csv_url) as resp:
            raw = resp.read()
        # ClubDesk liefert den Live-CSV-Export als Windows-1252 (nicht UTF-8).
        default_encoding = "windows-1252"
    return raw.decode(encoding or default_encoding)


def parse_rows(text):
    reader = csv.reader(io.StringIO(text), delimiter=";", quotechar='"')
    return [r for r in reader if r and (len(r) > 1 or r[0] != "")]


def list_races(header, rows):
    date_col_indexes = [i for i, h in enumerate(header) if h.strip() not in FIXED_COLUMNS]
    races = []
    for i, idx in enumerate(date_col_indexes, start=1):
        count = sum(1 for r in rows if len(r) > idx and (r[idx] or "").strip().lower() == "ja")
        races.append((i, idx, header[idx], count))
    return races


def select_race(races, selector):
    if selector.isdigit():
        for i, idx, name, count in races:
            if i == int(selector):
                return idx, name
        raise SystemExit(f"Kein Rennen mit Index {selector} gefunden (--list zeigt gueltige Indizes).")
    for i, idx, name, count in races:
        if selector in name:
            return idx, name
    raise SystemExit(f"Kein Rennen passend zu '{selector}' gefunden (--list zeigt alle Renntitel).")


def build_entrants(header, data_rows, race_idx):
    idx = {name: header.index(name) for name in
           ["Vorname", "Nachname", "Erhalten am", "Jahrgang", "Skiclub", "Kategorie"]}
    entrants = []
    for r in data_rows:
        if len(r) <= race_idx or (r[race_idx] or "").strip().lower() != "ja":
            continue
        entrants.append({
            "vorname": (r[idx["Vorname"]] or "").strip(),
            "nachname": (r[idx["Nachname"]] or "").strip(),
            "erhalten_am": parse_erhalten_am(r[idx["Erhalten am"]]),
            "jahrgang": (r[idx["Jahrgang"]] or "").strip(),
            "skiclub": (r[idx["Skiclub"]] or "").strip(),
            "kategorie": (r[idx["Kategorie"]] or "").strip(),
        })
    return entrants


def group_by_category(entrants):
    buckets = [{"name": name, "wave": wave, "entrants": []} for name, wave in CATEGORY_ORDER]
    unknown = {"name": "Weitere", "wave": 3, "entrants": []}
    cat_index = {name: i for i, (name, _) in enumerate(CATEGORY_ORDER)}
    for e in entrants:
        i = cat_index.get(e["kategorie"])
        bucket = buckets[i] if i is not None else unknown
        bucket["entrants"].append(e)
    if unknown["entrants"]:
        buckets.append(unknown)
    buckets = [b for b in buckets if b["entrants"]]
    for b in buckets:
        b["entrants"].sort(key=lambda e: e["erhalten_am"])
    return buckets


def build_table_rows(buckets, wave_times, is_massenstart):
    waves = [[], [], [], []]
    for b in buckets:
        waves[b["wave"]].append(b)

    table_rows = []
    bib = 1
    time = wave_times[0] if wave_times else "18:30:00"

    for wave_idx, wave_buckets in enumerate(waves):
        if not wave_buckets:
            continue
        wave_start_time = wave_times[wave_idx] if wave_idx < len(wave_times) else wave_times[-1]

        # For Einzelstart: jump to wave start time if it's later than current time
        if not is_massenstart:
            current_h, current_m, current_s = (int(x) for x in time.split(":"))
            wave_h, wave_m, wave_s = (int(x) for x in wave_start_time.split(":"))
            current_secs = current_h * 3600 + current_m * 60 + current_s
            wave_secs = wave_h * 3600 + wave_m * 60 + wave_s
            if wave_secs > current_secs:
                time = wave_start_time

        for b in wave_buckets:
            for e in b["entrants"]:
                table_rows.append([bib, time, e["nachname"], e["vorname"], e["jahrgang"], e["skiclub"], b["name"]])
                bib += 1
                if not is_massenstart:
                    time = add_seconds(time, SLOT_SECONDS)
            for _ in range(RESERVE_SLOTS_BETWEEN_CATEGORIES):
                table_rows.append([bib, time, "", "", "", "", "frei (Nachmeldung)"])
                bib += 1
                if not is_massenstart:
                    time = add_seconds(time, SLOT_SECONDS)
    return table_rows


def write_xlsx(out_path, race_header, table_rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "Startliste"

    ws.merge_cells("A1:G1")
    ws["A1"] = race_header
    ws["A1"].font = Font(bold=True, size=13, color="16213E")

    ws.merge_cells("A2:G2")
    ws["A2"] = ("Provisorische Startliste – solange die Anmeldung läuft, können sich Startnummern "
                "und Startzeiten noch ändern. Definitive Startnummer vor Ort an der Startnummernausgabe.")
    ws["A2"].font = Font(italic=True, size=9, color="5B4B1F")
    ws["A2"].alignment = Alignment(wrap_text=True)

    headers = ["Nr.", "Startzeit", "Nachname", "Vorname", "Jahrgang", "Skiclub", "Kategorie"]
    header_row = 4
    for col, h in enumerate(headers, start=1):
        c = ws.cell(row=header_row, column=col, value=h)
        c.font = Font(bold=True, color="EAF6FF")
        c.fill = PatternFill("solid", fgColor="16213E")
        c.alignment = Alignment(horizontal="left")

    thin = Side(style="thin", color="E7E0CC")
    for r, row in enumerate(table_rows, start=header_row + 1):
        for col, val in enumerate(row, start=1):
            c = ws.cell(row=r, column=col, value=val)
            c.border = Border(bottom=thin)
            if row[6] == "frei (Nachmeldung)":
                c.font = Font(italic=True, color="9AA3B2")

    widths = [6, 10, 18, 16, 10, 22, 32]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + i)].width = w

    ws.freeze_panes = f"A{header_row + 1}"
    wb.save(out_path)


def sanitize_filename(name):
    name = re.sub(r"[^\w\-. ]", "", name).strip().replace(" ", "_")
    return name[:120] or "Startliste"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--race", help="Rennen als Index (siehe --list) oder Substring des Renntitels.")
    parser.add_argument("--list", action="store_true", help="Alle Renndaten mit Index auflisten, nichts exportieren.")
    parser.add_argument("--csv-url", default=CSV_URL, help="Abweichende CSV-URL (Default: Live-ClubDesk-Export).")
    parser.add_argument("--csv-file", help="Lokale CSV-Datei statt Live-URL verwenden (z.B. zum Testen).")
    parser.add_argument("--encoding", help="CSV-Zeichenkodierung erzwingen (Default: windows-1252 fuer "
                                            "--csv-url, utf-8 fuer --csv-file).")
    parser.add_argument("--out", help="Ziel-Dateipfad (.xlsx). Default: exports/Startliste_<Renntitel>.xlsx im Repo-Root.")
    args = parser.parse_args()

    if not args.list and not args.race:
        parser.error("--race <Index|Substring> oder --list angeben.")

    text = fetch_csv_text(args.csv_url, args.csv_file, args.encoding)
    rows = parse_rows(text)
    header, data_rows = rows[0], rows[1:]

    races = list_races(header, data_rows)
    if args.list:
        for i, idx, name, count in races:
            print(f"{i}: {name}  ({count} Anmeldungen)")
        return

    race_idx, race_header = select_race(races, args.race)
    is_massenstart = "massenstart" in race_header.lower()
    wave_times = wave_times_for(race_header)

    entrants = build_entrants(header, data_rows, race_idx)
    buckets = group_by_category(entrants)
    table_rows = build_table_rows(buckets, wave_times, is_massenstart)

    if args.out:
        out_path = Path(args.out)
    else:
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        out_path = EXPORTS_DIR / f"Startliste_{sanitize_filename(race_header)}.xlsx"
    write_xlsx(out_path, race_header, table_rows)

    print(f"Geschrieben: {out_path}")
    print(f"Rennen: {race_header}")
    print(f"Teilnehmer: {len(entrants)}, Zeilen inkl. Reserveplätze: {len(table_rows)}")


if __name__ == "__main__":
    main()
