# Changelog

Alle bedeutenden Änderungen an der Nachtloipencup-Webseite werden hier dokumentiert.

## [2026-12-12]

### Changed
- **Einzelstart Startliste**: Implementierung der kontinuierlichen Zeitvergabe (Streckenzeiten fliessen nahtlos über Wellen hinweg, keine Pausen zwischen Wellen)
- **Fun-Kategorie**: Verschoben zur letzten Kategorie in Welle 3 (19:05 Uhr Startzeit)
- **Startlisten-Disclaimer**: Vereinfacht – entfernt die technische Angabe über den Einfrierzeitpunkt (Mittwoch 19.00 Uhr). Neue Meldung: "Diese Startliste ist provisorisch, solange die Anmeldung läuft. Die definitive Startnummer erhältst du an der Startnummernausgabe vor Ort."

### Fixed
- **Startlisten-Ladelogik**: Kritischer Fehler behoben, bei dem das Skript vor dem DOM bereit war. Hinzufügen von DOMContentLoaded-Listener und Retry-Logik.

---

## Versionsverlauf

Frühere Änderungen werden hier dokumentiert, wenn Meilensteine erreicht werden.
