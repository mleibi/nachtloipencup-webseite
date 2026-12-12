# Startliste-Regeln (Nachtloipencup)

Diese Regeln beschreiben, wie aus der Anmeldeliste (CSV-Export der ClubDesk-Tabelle, siehe [startliste.js](startliste.js)) pro Renndatum eine **Startliste** erzeugt wird. Gilt für die zukünftige Startliste-Funktion (noch nicht implementiert — reine Spezifikation).

## Datengrundlage

- Pro Renndatum (CSV-Spalte, z. B. `"10. Dezember 2026 - Davos - klassische Technik, Massenstart"`) werden nur Personen berücksichtigt, die für dieses Datum `"Ja"` angemeldet haben.
- Rennart (Massenstart / Einzelstart) wird aus dem Spaltentitel gelesen (enthält `"Massenstart"` oder `"Einzelstart"`).
- Die `Kategorie`-Spalte enthält einen der 13 exakten Werte aus dem Anmeldeformular:

  ```
  U10 Mädchen (2017/18)       U10 Knaben (2017/18)
  U12 Mädchen (2015/16)       U12 Knaben (2015/16)
  U14 Mädchen (2013/14)       U14 Knaben (2013/14)
  U16 Mädchen (2011/12)       U16 Knaben (2011/12)
  Juniorinnen Frauen (2007/08/09/10)
  Frauen (ab Jg. 2006)
  Junior Männer (2007/08/09/10)
  Männer (ab Jg. 2006)
  Fun (offen für alle)
  ```

## Kategorie-Reihenfolge & Wellen-Startzeiten

Kategorien starten in dieser festen Reihenfolge, gruppiert in drei "Wellen" (gemäss Haupttabelle auf der Webseite):

| Welle | Kategorien (in dieser Reihenfolge) | Start 10.12 / 21.1 / 18.2 | Start 25.3 |
|---|---|---|---|
| 1 | U10 Mädchen, U10 Knaben, U12 Mädchen, U12 Knaben | 18:30 | 18:00 |
| 2 | U14 Mädchen, U14 Knaben, U16 Mädchen, U16 Knaben, Juniorinnen Frauen, Frauen | 18:45 | 18:15 |
| 3 | Junior Männer, Männer, Fun | 19:05 | 18:35 |

(Reihenfolge innerhalb einer Welle: Mädchen/Frauen vor Knaben/Männer je Alterskategorie, wie in historischen Startlisten 2025.)

## Massenstart

- Alle Kategorien einer Welle starten **gemeinsam** zur Wellen-Startzeit.
- Tabelle hat dieselben Spalten wie beim Einzelstart (Nr., Startzeit, Nachname, Vorname, Jahrgang, Skiclub, Kategorie) — Startzeit ist für alle Personen derselben Welle identisch.
- Fortlaufende Startnummern für das gesamte Rennen, wie beim Einzelstart.

## Einzelstart

- Fortlaufende Startnummern für das **gesamte Rennen** (nicht pro Kategorie neu beginnend).
- Innerhalb einer Kategorie startet jede Person **20 Sekunden** nach der vorherigen, beginnend bei der Wellen-Startzeit.
- Zwischen zwei Kategorien werden **2 reservierte Leer-Startplätze** (= 40 Sekunden, je 2×20s) eingefügt, für kurzfristige Nachmeldungen. Diese Plätze erscheinen in der Liste ohne Namen.
- Die Startzeit **fließt kontinuierlich** von einer Kategorie zur nächsten fort (keine Sprünge zu neuen Wellen-Startzeiten). Am Anfang jeder neuen Welle wird die Startzeit (falls nötig) auf die jeweilige Wellen-Startzeit gesetzt; danach läuft die Uhr linear weiter, unabhängig von den ursprünglichen Wellen-Startzeiten.
- **Beispiel Ablauf:** Welle 1 (U10 M/K, U12 M/K) startet bei 18:30, Welle 2 (U14, U16, Frauen) sollte bei 18:45 starten. Wenn Welle 1 aber bereits 18:35 erreicht hat, startet Welle 2 trotzdem erst bei 18:45 (der Wellen-Abstand ist der Buffer). Falls Welle 1 länger dauert und 18:50 noch nicht zu Ende ist, wird Welle 2 ab 18:50 fortgesetzt (nicht vorverzogen).

## Reihenfolge innerhalb einer Kategorie

- Teilnehmer werden nach **Anmeldezeitpunkt** (CSV-Spalte "Erhalten am") sortiert, nicht zufällig gemischt.
- Grund: Eine zufällige Reihenfolge müsste bei jeder neuen Anmeldung komplett neu gewürfelt werden (ändert sich die Anzahl Personen, ändert sich die ganze Permutation) — das würde Startnummern/-zeiten bereits angemeldeter Personen ständig verschieben. Nach Anmeldezeitpunkt sortiert landet eine neu dazukommende Person immer **ans Ende ihrer Kategorie**, ohne bereits vorhandene Personen zu verschieben.
- Bewusst **kein** fixes Nummern-Kontingent pro Kategorie (z. B. "Kategorie X bekommt immer Bibs 50-65") — das wäre für eine Vereins-Breitensport-Veranstaltung unnötig komplex (KISS). Die Liste ist explizit **provisorisch**; die definitive Startnummer wird vor Ort an der Startnummernausgabe abgeholt. Kleine Verschiebungen bei späten Anmeldungen (eine frühere Kategorie wächst) sind akzeptiert.
- Die 2 reservierten Leerplätze gelten nach **jeder** Kategorie, auch der letzten einer Welle (nicht nur zwischen Kategorien derselben Welle).

## Einfrieren der Startliste

- Die Startliste wird pro Renndatum jeweils **Mittwoch 19.00 Uhr vor dem Rennen** eingefroren (alle Rennen finden donnerstags statt, das ist also der Vorabend des Rennens).
- Dieser Zeitpunkt liegt bewusst 1h nach dem offiziellen Anmeldeschluss auf der Hauptseite ("📝 Anmeldung": "Online anmelden bis jeweils Mittwoch 18.00 Uhr vor dem Rennen") – als Puffer, um allfällige letzte Anmeldungen noch verarbeiten zu können, bevor die Liste fixiert wird.
- Ab diesem Zeitpunkt wird die Startliste für das jeweilige Renndatum **eingefroren**: Anmeldungen mit einem "Erhalten am"-Zeitstempel danach werden bei der Berechnung ignoriert (regulär sollte ClubDesk ab Anmeldeschluss ohnehin keine neuen Online-Anmeldungen mehr entgegennehmen; der Filter ist primär eine Absicherung).
- Die Seite ruft die CSV weiterhin bei jedem Aufruf live ab, filtert aber nach dem Einfrier-Zeitpunkt konsequent auf den Stand von damals, sodass sich Startnummern/-zeiten danach nicht mehr ändern.
- Jedes Renndatum hat seinen **eigenen** Einfrier-Zeitpunkt (abhängig vom jeweiligen Renndatum) – ein bereits eingefrorenes Rennen beeinflusst andere, noch offene Renndaten nicht.
- Ein eingefrorenes Rennen zeigt zusätzlich einen Hinweis ("🔒 Startliste eingefroren – wird nicht mehr aktualisiert.") an.

## Anzeige

- Jede Renn-Sektion zeigt oberhalb der Tabelle die Anzahl angemeldeter Teilnehmer (ohne Reserveplätze) an.
- Ein Dropdown ("Rennen auswählen") erlaubt die Auswahl eines einzelnen Renndatums oder "Alle Rennen" (Standard: alle gestapelt sichtbar).
- Die Auswahl blendet nur die Anzeige ein/aus (reines CSS `display`), es wird nichts neu berechnet.

## Offene Punkte für die Implementierung

- Die 2 reservierten Leerplätze pro Kategorie sind ein Startwert und bei Bedarf anpassbar.
- E-Mail wird wie bei der Anmeldeliste nie angezeigt. "Erhalten am" wird nur intern zur Sortierung verwendet, nie angezeigt.

