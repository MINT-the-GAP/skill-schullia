# Autorenplan für neue und fachlich geänderte Aufgaben

Lege den Plan nach der Suche und vor dem ersten Entwurf in einer temporären
JSON-Datei ab. Halte pro eigenständiger Lernhandlung fest, was am Ende als
Antwort vorliegen muss. Plane bei einer Überarbeitung nur neue oder fachlich
geänderte Teile. Für die reine Sprachkorrektur nach dem Ausgabevertrag gilt
der vorhandene Referenzvergleich.

| Feld | Inhalt |
|---|---|
| `originals` | Mindestens drei verschiedene echte Aufgaben aus dem öffentlichen Index. Die Auswahl erfolgt nach Lernhandlung und Niveau. |
| `templates` | Belege aus den geprüften Original-READMEs aller gewählten Funktionstemplates. Mehrere Belegzeilen derselben README sind möglich. Eine leere Liste ist bei begründeter nativer Umsetzung zulässig. |
| `parts` | Je eigenständigem Teil `action` als sichtbare Lernhandlung, `response` aus der Tabelle unten, `original` als 1-basierte Position in `originals`, `transfer` als konkrete Übernahme und fachliche Anpassung sowie `templates` als Liste zugehöriger Quellen-IDs. |

Jeder Quellenbeleg enthält `source_id`, `path`, `revision`, `line` und
`quote`. `quote` ist ein kurzer wörtlicher Ausschnitt aus der angegebenen
Originalzeile. Lies außerdem den ganzen Aufgabenabschnitt beziehungsweise
die relevanten API-Abschnitte zu Argumenten, Einstellungen und Abhängigkeiten.
Suche nach Lernhandlung, Fachthema und möglichem Makro. Wenn die erste
Suchphrase nichts ergibt, suche die deutsche und englische Makrovariante oder
verwende eine gezielte Textsuche in der passenden Sammlung.

| `response` | Erwartete Leistung und Prüfung |
|---|---|
| `drawing` | Lernende zeichnen einen Graphen. Coordinate-README belegen und Freihandwerkzeug und Rekonstruktion auf demselben Board des Aufgabeabschnitts einsetzen. |
| `reasoning` | Lernende formulieren eine eigene Erklärung, Begründung oder Beurteilung. Die LLMQuiz-README und ein vollständiges Kriterienprofil verwenden, wenn eine automatische Rückmeldung gewünscht und geeignet ist. |
| `ocr-work` | Lernende erfassen einen handschriftlichen Rechenweg für einen unterstützten Typ. Canvas-OCR-README und `@BerechneOCR` mit dem einschlägigen Profil verwenden. |
| `choice` | Lernende wählen, unterscheiden oder erkennen. In `reason` steht, warum genau diese Auswahl die gewünschte Leistung sichtbar macht. |
| `other` | Eine andere konkrete Antwortform wie Eingabe mit Algebrite, Markierung, Zuordnung oder Konstruktion. In der Schlussprüfung die geplante Interaktion und ihren Prüfweg nachvollziehen. |

Wenn ein manueller Prüfweg für `drawing`, `reasoning` oder `ocr-work`
fachlich erforderlich oder ausdrücklich gewünscht ist, beschreibe ihn in `manual_review`
und gib an, woran die Originalleistung geprüft wird. Eine vorgerechnete,
vorgezeichnete oder vorformulierte Lösung reicht dafür ebenso wenig wie eine
Ersatz-Auswahlfrage. Trenne tatsächlich gewünschte kurze Auswahlteile im Plan
von einer längeren Begründung oder Zeichnung.

Prüfe den Plan vor dem Entwurf:

```text
python scripts/validate_lia.py --authoring-plan PLAN.json
```

Ergänze nach dem Schreiben je Teil das Feld `lines` mit dem inklusiven
1-basierten Zeilenpaar des zusammenhängenden Entwurfsabschnitts. Bei einer
Zeichnung umfasst der Bereich auch den vorbereiteten Boardteil und das Quiz.
Starte dann die strikte Prüfung mit dem gleichen Plan und dem gewählten Profil:

```text
python scripts/validate_lia.py ENTWURF.md --profile course --strict --authoring-plan PLAN.json
```

Der Prüfer gleicht Zeilenbelege mit den lokal gespeicherten öffentlichen
Originalen ab und erkennt einige typische Vertauschungen der Antwortform.
Prüfe die tatsächliche fachliche Leistung und alle Layout- und Bedienwege
zusätzlich anhand der Ausgabe. Im kurzen Prüf-Witness nennst du das prägende
Original mit Pfad, Zeilen und Revision, den übernommenen Aufgabenaufbau,
die gewählte Interaktion samt API-Beleg sowie das Prüfergebnis. Die temporäre
Datei gehört weder in den Kurs noch in die Versionsverwaltung.
