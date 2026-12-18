# Korpus und Index

## Generierte Artefakte

`scripts/sync_sources.py` erzeugt unter `corpus/`:

- `sources/<id>/files/`: vollständige lokale Quellsnapshots
- `sources.json`: Quellen, Revisionen, Lizenzen und Aktualitätsstatus
- `files.jsonl`: Inventar aller Dateien einschließlich Binärdateien
- `state.json` und `sync-report.json`: Sync-Zustand und Fehler

`scripts/build_index.py` erzeugt:

- `index.sqlite`: kanonischer Suchindex
- `tasks.jsonl`, `quizzes.jsonl`, `macros.jsonl`, `operators.jsonl`:
  deterministische Austauschformate

## SQLite-Tabellen

- `sources`: Quelle, Branch, Commit, Lizenz und Zustand
- `documents`: Dateiinhalt, Header, Überschriften und Parserwarnungen
- `tasks`: Aufgabenaufforderung, Operatorbefunde, Quiztypen und Makros
- `quizzes`: einzelne Syntaxknoten mit 1-basierten Zeilen
- `macros`: Makroaufrufe und Definitionen
- `operators` und `operator_occurrences`: normalisierte Operatoren und Belege
- `search_items` und optional `search_fts`: begrenzte Volltextsuche

Jeder abgeleitete JSONL-Datensatz enthält `_provenance` mit Quelle, Commit,
Pfad, Hash, Zeilen und gepinntem GitHub-Link.

## Kontextdisziplin

Lade nie pauschal den gesamten Korpus in den Modellkontext. Suche zuerst,
begrenze Trefferzahl und Ausgabegröße und lies danach nur die relevantesten
lokalen Originaldateien. Verwende `rg` zusätzlich für exakte Syntaxsuche.

## Suchansicht für die Autorenauswahl

`search --examples single|weekly|task` begrenzt auf reguläre Originale
und liefert zusätzlich die Seitenzeilen in `details.context`. `weekly`
verwirft Dateien mit Platzhalterstationen, `task` erlaubt darin ausgearbeitete
Abschnitte. Andere Kurse erfordern einen manuellen Vergleich der passenden
Quellen. Der benannte Modus ändert kein Ausgabeprofil. Die Auswahl ist durch
das Suchfenster begrenzt und ersetzt keine vollständige Bestandszählung.

`--macro Reconstruction` sucht den deutschen und englischen Aufruf samt
Optionsvarianten. `--type task --quiz-type template_quiz` prüft die
`macro_roles` ergänzend zum unveränderten nativen `quiz_types`-Feld.
`display` bezeichnet hier ein Anzeige- oder Bedienmakro ohne eigenes
bewertetes Quiz, `hint` eine Hilfe, `other` ungeklärte oder sonstige
Aufrufe. Definitionszeilen werden keine Aufgabenbelege. Zähle pro Einsatz
nur die geschriebene Antwortform. Ein Hint ist keine Eingabe. Ein internes
Quiz einer Makroexpansion wird weder simuliert noch zusätzlich gezählt.

Seit Parser 4 bleibt das SQLite- und JSONL-Schema unverändert. Aufforderungen
in Hint-Zeilen und manuellen Lösungsblöcken eröffnen keine Parserblöcke.
`task_type` zählt Antwortformen ohne Hints und berücksichtigt aufgerufene
Quizmakros als `template_quiz`. Mehrere verschiedene Formen ergeben `mixed`.
Eine Suche nach einem nativen Marker und einem Makro kann denselben Block
treffen. Bei der Zählung nach `task_id` zusammenführen. Definitionen, interne
Makroexpansionen und Beispiele in Codeblöcken sind keine Antwortformen.
Bei Änderungen der Rollenzuordnung auch die Parserrevision prüfen.
