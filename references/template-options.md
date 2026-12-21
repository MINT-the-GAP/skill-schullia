# Template-Auswahl und vollständige Optionsprofile

## Standard: passende Funktionen sind bereits enthalten

Lies diese Einsatzmatrix bei jeder Kurserstellung einmal vollständig. Lade
danach nur die passenden Detailreferenzen und Originalquellen. Wähle aus dem
gesamten Spektrum, auch wenn der Prompt keine Makronamen nennt. Erstelle eine
fachlich sinnvolle, reichhaltige erste Fassung mit ausdrücklich konfigurierten
Zusatzoptionen: Der Nutzer soll passende Funktionen entfernen können, statt
sie erst nachfordern zu müssen.

`lia-board-mode` ist als importgesteuerte Basis das einzige Template, das jeder
neue vollständige `course`- und `weekly`-Kurs direkt importiert. Beim Profil
`weekly` kommen `lia-freeze-v2` und danach `lia-mathpath` als feste
Profilimporte hinzu. Bei neuen Einzelaufgaben gilt der
[Sammlungskopf](../assets/schullia-collection-template.md) einschließlich
der Ausnahmen im [Ausgabevertrag](authoring-contract.md#profil--und-funktionsimportvertrag).
Alle übrigen Ergänzungen bleiben vom
tatsächlichen Kursbedarf beziehungsweise von einer verwendeten Funktion
abhängig; `lia-loot` bleibt nachgelagert.

Für jedes gewählte Template prüfe öffentliche Makros, Varianten, Argumente,
optionale Parameter, Defaults, native Quizattribute und Abhängigkeiten.
Berücksichtige zu einer Aufgabenfamilie auch Rückmeldung, Lösung, Wiederholung,
Darstellung und Eingabehilfen. Verwende dafür das belegte Autorenformat;
interne Helfer oder beliebige JavaScript-Konfiguration sind keine öffentliche
Makro-API. Ein fehlendes öffentliches Optionsargument wird nicht erfunden.

Schreibe geeignete Optionen im tatsächlichen Aufruf oder lokalen Kommentar
aus und gruppiere sie lesbar. Kennzeichne abgeleitete Schwellen und Zeiten als
didaktische Wahl, nicht als garantierte technische Defaults. Liefere
einsatzfähige Aufgaben, keine Sammlung auskommentierter Alternativen.
Entfernen darf andere Aufgaben nicht beschädigen: benötigte gemeinsame Importe
bleiben bestehen, bis ihr letzter Verbraucher entfernt ist.

Explizite Einschränkungen wie „nur native Quizze“, „ohne Sprachprüfung“,
„kurz“ oder eine feste Aufgabenzahl gehen vor. Aktiviere keine widersprüchlichen
Optionen: Ein statisches Koordinatenbild ist kein interaktives Quiz; ein
Satzbaucheck passt zu ganzen Sätzen, nicht zu einer gesuchten Einzelzahl.
Die nachgelagerte lia-loot-Route mit ihrem Klärungsgate bleibt separat.

## Wiederverwendung je Interaktion

Vergleiche native Eingabe, öffentliches Makro und Kombinationen am realen
Einsatz. Entscheide nach erwarteter Leistung, Rückmeldung und Bedienbarkeit.
Suche vor einer Sonderlösung anhand der Tätigkeit sowie deutscher und
englischer Makronamen. Prüfe zu jedem Kandidaten die gepinnte README,
zulässige Optionen, vorhandene Auswertung und Wiederholung. Ein
Index- oder Quiztyp-Fehltreffer belegt keine fehlende Funktion.

- Zahlenwert mit Handschrift → Eingabe und `@canvas`, für Gleichwertigkeit
  Algebrite, für unterstützte Rechenwege `@BerechneOCR`.
- Korrekturen → Orthography, Textstellen → Marker, inhaltliche Begründungen
  → vollständig konfigurierte LLM-Bewertung, soweit fachlich passend.
- Grafisches Ableiten → Ausgangsgraph, Freihandstift und Prüfung des von Lernenden
  gezeichneten Ableitungsgraphen mit Coordinate-Rekonstruktion. Übernimm den
  Aufbau eines passenden [Originals](task-archetypes.md#grafisches-ableiten).
- Tabellenbearbeitung als Lernhandlung → prüfe die [SpreadSheet-Quizze](template-math.md#spreadsheet-quizze-im-lokalen-stand).
  Für das Auslesen eines einzelnen Tabellenwerts genügt oft eine native Eingabe.
- Kurze parallele Teile → DynFlex. Geometrie, Funktionen und Konstruktionen
  → [Coordinate-Beispiele](authoring-examples.md). Eine bestehende
  Makrolösung hat Vorrang vor eigenen JS-, SVG-, CSS- oder JSXGraph-Nachbauten.

Gib bei einer notwendigen Ausnahme die konkrete unerfüllte Anforderung,
geprüfte README-Stelle und kleinste Ergänzung an. Ein ausdrücklich gewünschter
Programmierauftrag bleibt zulässig.

## Einsatzmatrix aller geprüften Templates

Stand: 27 Templates im synchronisierten Quellenumfang, einschließlich der sechs
konfigurierten LiaTemplates. Revisionen und README-Prüfsummen stehen im
[Prüfkatalog](template-catalog.json). Die Detailreferenzen enthalten die
öffentlichen Makros und Optionsfamilien mit Quellenzeilen.

| Lernziel oder Kursbedarf | Template und mitzuprüfende Möglichkeiten | Details |
|---|---|---|
| Offene Antworten erklären, begründen, vergleichen | `lia-llm`: `@LLMQuiz`, Kriterien/Coverage, Inhalt, Rechtschreibung, Satzbau, Feedback, Lösung, Engine und Denkbudget | [Sprache](template-language.md) |
| Wörter korrigieren, Texte überarbeiten, Diktat | `lia-orthography`: Wort-/Textvarianten, Hilfen und native Quizoptionen; Groß-/Kleinschreibungsgrenze beachten | [Sprache](template-language.md) |
| Wörter, Sätze, Begriffe und Ergebnisse zuordnen | `lia-kachel`: native Drop-Ziele, Kachelbeschriftung/Antwort, `@Kachelfolge`, gruppenweise `@KachelgruppeN` mit `@KachelgruppenCheck`, Reihenfolge ausdrücklich prüfen | [Sprache](template-language.md) |
| Textstellen untersuchen, Kategorien markieren | `lia-marker`: globaler Marker, `@TextmarkerQuiz`, alle sechs Farben, beliebige Farbe, Demonstrationsmarkierung, Lösung und native Gates | [Sprache](template-language.md) |
| Aussprache, Vorlesen, gesprochene Antworten | `Speech-Recognition-Quiz`: `@SpeechRecognition`, Sprache, Sollphrase und Transkriptfeedback | [Sprache](template-language.md) |
| Begriffe, Vokabeln und kurze Aufgaben wiederholen | `lia-flashcards`: Wendekarten und native Quizze im Stapel, Wiederholungsdurchgänge und lokaler Lernstand | [Kurs](template-course.md#lia-flashcards) |
| Handschrift, Rechenwege, Skizzen und OCR | `lia-canvas-ocr`: Zeichenflächen, OCR, Rechenwegprüfung und Zeilenrückmeldung | [Mathematik](template-math.md) |
| Koordinaten, Punkte, Formen, Konstruktionen | `lia-coordinate`: System, Zeichenwerkzeuge, Quizvarianten, Toleranzen, Feedback und kombinierte Prüfungen | [Mathematik](template-math.md) |
| Gleichstrom-Schaltpläne zeichnen, ergänzen und prüfen | `lia-electro`: Editor, Komponenten- und Kabelmakros, Exportprofil und Ergänzungsquiz; direkter JSXGraph- und Coordinate-Import erforderlich | [Elektrotechnik](template-electro.md) |
| Brüche, Flächenanteile, Strichlisten | `lia-Mathe`: Kreis-/Rechteckquiz, Anzeigevarianten, `@Strichliste` und `@liaQuizC` | [Mathematik](template-math.md) |
| Erklärungen und Begriffsunterstützung | `lia-mathpath`: Explain-Themen, Glossar, Tooltips und `@Lernpfad` mit Kontext aus `@ADetails` | [Mathematik](template-math.md) |
| Flächen legen, Polyominos, Hundertertafel | `lia-pentominos`: freie Darstellung und Quiz, Steintypen, Zahlen und Transformationen | [Mathematik](template-math.md) |
| Rechenhilfe direkt am Antwortfeld | `lia-calculator`: wissenschaftlicher Rechner oder Grundrechenprofil, Rechenverlauf und Ergebnisübergabe | [Mathematik](template-math.md#lia-calculator) |
| Messwerte erfassen und Daten auswerten | `SpreadSheet`: editierbare Arbeitsblätter mit Zellformeln, Spaltentypen sowie Suche und Sortierung | [Mathematik](template-math.md#spreadsheet) |
| Zahlenfolgen in Zellen eintragen und Ergebnisraster füllen | `SpreadSheet`: Folgenquiz, adressierte Zell- und Bereichsprüfung, Teilauswertung bei Zellantworten; verfügbar im geprüften lokalen Stand | [Lokale Quiz-API](template-math.md#spreadsheet-quizze-im-lokalen-stand) |
| Symbolische Mathematik und gleichwertige Terme | `Algebrite`: CAS-Auswertung, Gleichwertigkeitsprüfung, Toleranzen, Intervalle und Gleichungen | [Mathematik](template-math.md) |
| Dynamische Geometrie und mathematische Visualisierung | `JSXGraph`: `@JSX.*`, Board-Konfiguration und Einbettung | [Mathematik](template-math.md) |
| Nebeneinander angeordnete Material-/Aufgabenflächen | `lia-DynFlex`: Container, Größen und Interaktionsvarianten | [Kurs](template-course.md) |
| Schreiben und Markieren in Präsentationen | `lia-annotation`: importgesteuerte Zeichenleiste und Konfiguration | [Kurs](template-course.md) |
| Basis vollständiger Kurse; Tafelansicht und Lesbarkeit | `lia-board-mode`: importgesteuerte breite Ansicht, Schriftgröße und Anzeigeoptionen; `@autoscrolling` nur bei Bedarf | [Kurs](template-course.md) |
| Navigation in längeren Kursen | `lia-navigation`: Inhaltsverzeichnis, Lesezeichen und aufgeklappte Ebenen | [Kurs](template-course.md) |
| Einheitliche Quizvorgaben | `lia-globalquiz`: `@global`, lokale Ausnahmen; Parserattribute weiterhin lokal schreiben | [Kurs](template-course.md) |
| Wiederholen und Rücksetzen einzelner Aufgaben | `lia-resetter`: Resetvarianten, Rekonstruktion und Grenzen pro Abschnitt | [Kurs](template-course.md) |
| Zeitgesteuerte Lösungsfreigabe | `lia-timer`: Dauer, Start und Freigabeverhalten | [Kurs](template-course.md) |
| Arbeitsstand sichern und abgeben | `lia-freeze-v2`: `@Abgabe`, Snapshot und Freeze-Einstellungen | [Kurs](template-course.md) |
| Noten und Musik hören | `ABCjs`: ABC-Notation, Darstellung und Wiedergabe | [Kurs](template-course.md) |
| Mikrocontroller und Schaltungen simulieren | `AVR8js`: Code-/Schaltungsblöcke, Simulator und Abhängigkeiten | [Kurs](template-course.md) |
| Kurs nachträglich gamifizieren | `lia-loot`: vollständiger vorhandener Optionskatalog; zunächst fertiger Basiskurs, dann Gamification-Route | [Loot](lia-loot.md), [Katalog](lia-loot-options.json) |

## Offene Antworten: LLMQuiz von Anfang an vollständig konfigurieren

Für eine in ganzen Sätzen zu beantwortende, mehrteilige Inhaltsaufgabe
verwende als bevorzugtes Autorenprofil Kriterienbewertung mit ausdrücklich
gesetztem `coverage`, `solution=1`, `feedback=1`, `assessmentengine=quality`,
`Rechtschreibung=1` und `Satzbau=1`. Plane eine semantische Schwelle sowie
`maxthinkingtime` und `maxthinkingtokens` passend zur Lerngruppe. Die
ausführliche geprüfte Syntax und ein vollständiges Beispiel stehen in
[template-language.md](template-language.md). Kopiere nicht bloß `@LLMQuiz`.

Prüfe bei einer offenen Begründung vor der Übergabe einen zweiten korrekten
Lösungsweg und eine plausible, aber unvollständige Antwort an den Kriterien.
Eine gültige Alternative darf an keinem unbeauftragten Zwischenschritt
scheitern. Formuliere Kriterien wegneutral oder grenze einen ausdrücklich
gewünschten Lösungsweg schon im Auftrag ein. Dokumentiere die Gegenprobe.
Das ist eine fachliche Prüfung. Eine tatsächliche Modellantwort darf nur
nach einem ausgeführten Lauf behauptet werden.

Lege unabhängige Inhaltskriterien an, damit Coverage tatsächlich einzelne
geforderte Aspekte abdeckt. Setze die Musterlösung hinter
`<!-- lia-llm:solution -->` und Kriterien jeweils hinter
`<!-- lia-llm:criterion -->`. Coverage ist nur in diesem Kriterienformat
wirksam; kombiniere es nicht mit `operator` oder alternativen Musterlösungen.
Für eine echte Operatorbewertung wähle das dort beschriebene Operatorprofil.

Die Sprachprüfungen sind zusätzliche Rückmeldungen nach einem separaten
Lernendenklick. Sie verändern die Inhaltsbewertung nicht. Versprich keine
automatische fachliche Korrektheit oder verbindliche Gesamtnote. Bei
Einzelwörtern oder Stichpunkten passe das Profil an die erwartete Antwortform
an; bei ganzen Sätzen sind Rechtschreibung und Satzbau bereits aktiviert.

## Import- und Kombinationsprüfung

Prüfe den einmaligen Hauptkopf jedes gewählten Templates: öffentliche Makros,
importgesteuerte Effekte sowie benötigte Bibliotheken und Styles. Füge
benötigte direkte Template-Imports hinzu; verlasse dich nicht auf transitive
Imports. Setze `lia-board-mode` in neuen vollständigen Kursen als einmaligen
Basisimport; der Import allein verlangt weder `mode:` noch
`@autoscrolling`. Behalte in vorhandenen Kursen die bestehende
Importreihenfolge bei und verwende darüber hinaus keine Bibliotheken oder
Varianten ohne passenden Aufruf beziehungsweise benötigten Effekt.

Vergleiche native Attribute, lokale Optionen und globale Vorgaben nach der
jeweiligen Prioritätsregel. Kontrolliere insbesondere LLM-Kriterien gegenüber
Operatorprofil, Kachel-Reihenfolge, Coordinate-IDs und Static-Modus, globale
Quizattribute gegenüber Parserattributen sowie Reset-/Freeze-/Timer-Effekte.
Übertrage eine Quizoption nicht ohne Beleg auf alle Templates.

## Neue Templates und Änderungen bemerken

Der lesende Prüfer entdeckt alle synchronisierten `MINT-the-GAP/lia-*`-Repos
und die Quellen der Sammlung `template-reference`. Er meldet auch bisher
unkatalogisierte Templates. Er schreibt nichts in den Korpus:

```text
python scripts/template_inventory.py --check
python scripts/template_inventory.py --source lia-llm --json
```

Die Detailausgabe liefert README-Pfad, Commit, Definitionszeilen und
Dokumentationsabschnitte. Headerdefinitionen enthalten auch interne Helfer
und Onload-Konfiguration; sie sind keine öffentliche API-Liste. Autorensyntax
entscheidet sich anhand der kuratierten Referenz und der gelesenen README.

Führe `--check` nach einer Synchronisierung und vor Template-Generierung aus.
Bei neuer Revision, geänderter README oder fehlender Referenz lies die
betroffenen Originalquellen und berücksichtige ihre zusätzlichen Optionen.
Arbeite danach innerhalb der beauftragten Aufgabe weiter; ein Prüfhinweis
ist keine neue Zustimmungsfrage. Behaupte bis zur Nachprüfung keine aktuelle
Vollständigkeit. Bei Skillpflege aktualisiere die betroffene Detailreferenz
und erst anschließend ihren Eintrag in `template-catalog.json`.

Rückgabecode `1` bedeutet nachzuprüfende Abdeckung, `2` fehlende oder ungültige
Eingaben. Die Prüfung verifiziert Revisionen, README-Hashes und Referenzdateien;
sie ersetzt weder die semantische API-Prüfung noch einen Browserlauf.
