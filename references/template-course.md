# Kurs-, Layout-, Abgabe- und Fachmedien-Templates

## API-Abgleich vom 18. und 20. Dezember 2026

Die folgenden Belege aktualisieren die betroffenen Familien. Bei abweichenden
älteren Beispielen haben diese Regeln und die verlinkte Original-README Vorrang.
Die bisherigen Tabellen und Zeilenangaben weiter unten dokumentieren ihren
damaligen Stand. Verwende für die aktuelle Lektüre die hier verlinkte Revision
und den Prüfkatalog. Prüfung statisch, ohne Browserausführung.

- [ABCjs, Z. 23–165](https://github.com/LiaTemplates/ABCjs/blob/72495098ab9588d5d8a2943d6c54306772d801b2/README.md#L23-L165) — `@ABCJS.renderWith` trägt Wiedergabeoptionen am Block. Für eingebettete Noten oder reine Wiedergabe `@ABCJS.inline`, `@ABCJS.inlineWith` bzw. `@ABCJS.play` prüfen.
- [lia-annotation, Z. 11–104](https://github.com/MINT-the-GAP/lia-annotation/blob/baa6c1c82bf1ddcc5667aa2ace14796271b0f3b1/README.md#L11-L104) — Zeichenleiste beim Import, OCR-Schaltfläche bei vorhandenem Anbieter. Skizze zu DGS ist experimentell. Im Sammlungskopf stehen Canvas, JSXGraph und Coordinate davor. Neu erzeugte DGS-Boards starten mit 525 × 375 Pixeln. [Implementierung, Zeilen 27–30](https://github.com/MINT-the-GAP/lia-annotation/blob/baa6c1c82bf1ddcc5667aa2ace14796271b0f3b1/src/overlay.ts#L27-L30).
- [lia-board-mode, Z. 11–127](https://github.com/MINT-the-GAP/lia-board-mode/blob/ed0a14283b146a62cbba9eb64eba4293f0ef1b4c/README.md#L11-L127) — Schrift- und Ansichtsbedienung bereits durch Import. `data-lia-only` schränkt Inhalte auf den Modus ein. `@autoscrolling` ist optional und wird nicht vorsorglich aktiviert.
- [lia-DynFlex, Z. 190–203](https://github.com/MINT-the-GAP/lia-DynFlex/blob/c04f1334191b624819080452cd11d84a4d256c75/README.md#L190-L203) — `data-columns` legt die Anfangsspalten fest. Individuelle Startbreite hat Vorrang vor `data-widths`, dann `data-basis`, dann Spaltenzahl. Bei höchstens 420 px Viewport oder 599 px Container den mobilen Umbruch beachten (Z. 534–546).
- [lia-freeze-v2, Z. 132–296](https://github.com/MINT-the-GAP/lia-freeze-v2/blob/9275d850d7287185625d5995f350097791e4397d/README.md#L132-L296) — `@ADetails` mit BE und Tags an die jeweilige Bewertung binden. `@Auswertung(F12;Tab;Time)` bleibt der Wochenabschluss. `Send` verändert das Prüfverhalten und ist kein stiller Zusatz.
- [lia-globalquiz, Z. 131–429](https://github.com/MINT-the-GAP/lia-globalquiz/blob/962c36d3f1d720202eb97a51e344c524612a5613/README.md#L131-L429) — Lokale Kommentare überschreiben `@global`, `@globalforced` hat Vorrang. `@TasteNeu(Pfeiltasten=sperren;lokal)` gilt lokal. `@TutorialQuizStart` und `@TutorialQuizEnd` begrenzen einen verpflichtenden Tutorialbereich.

Diese Referenz erfasst die öffentlichen Makros und Optionsfamilien der unten genannten commit-gepinnten Templates. Bei Kurserstellung passende Familien von Anfang an mitdenken: konsistente Quizbedienung, Wiederholung, Abgabe, Tafelbedienung, flexible Darstellung und fachliche Medien. Einen reichhaltigen Entwurf anhand des Lernziels ausarbeiten; nicht erst auf Nachfrage die dokumentierten Varianten suchen. Unvereinbare Varianten sind konkrete Alternativen und werden nicht gleichzeitig aktiviert.

Die Importform lautet `import: https://raw.githubusercontent.com/<Organisation>/<Repo>/<Revision>/README.md`. Die Tabelle nennt überprüfte Revisionen; `main` bezeichnet dagegen einen veränderlichen Stand. Die Original-READMEs wurden vollständig gelesen. Sie sind Dokumentation beziehungsweise Definitionen, keine realen Vergleichskurse. Bei einem neueren Korpus dessen README prüfen und Belege aktualisieren. Tatsächlich verwendete Templates direkt in den Kurskopf importieren; verschachtelte Demo-Imports ersetzen keine direkten Abhängigkeiten.

| Organisation / Repository | Geprüfte Revision | Öffentliche Oberfläche |
| --- | --- | --- |
| MINT-the-GAP/lia-globalquiz | `ea2e0b5608e8d0c08ddde859900474174e3e02e5` | `@global`, `@globalforced`, `@Global.version` |
| MINT-the-GAP/lia-timer | `4fde4c52cab2e1ea49e36b22d50d1cf4844e249b` | Quiz-Kommentarattribute, keine Kursmakros |
| MINT-the-GAP/lia-resetter | `15cd02359cccd42aa8e48c232332be9c076115ce` | `@resetter`, `@ResetterRekonstruktion`, `@ResetterReconstruction`, `@Resetter.version` |
| MINT-the-GAP/lia-freeze-v2 | `2a54e085d3cb14ea4b5f62b6685a5e4ea2a01236` | `@Abgabe`, `@Auswertung`, `@ADetails`, `@Exam` |
| MINT-the-GAP/lia-board-mode | `012f1565c41a0411f63f35b9ddf8db1ecab44847` | `@autoscrolling`, `data-lia-only`, `horizontal-quiz`, Autorennotizen und importgesteuerte Tafelbedienung |
| MINT-the-GAP/lia-DynFlex | `7e0b6f82810551b9499e68752b9cbf2edfc72b5b` | HTML-Klassen und Containerattribute, keine Kursmakros |
| MINT-the-GAP/lia-annotation | `0cad0d59c6a2192e753b296dd7ce667ad777c070` | Toolbar und Integrations-API, keine Kursmakros |
| MINT-the-GAP/lia-navigation | `488ff6d670f9bd5a2291411a884c118adc72a3e3` | automatisches Inhaltsverzeichnis, keine Kursmakros |
| LiaTemplates/ABCjs | `385c4c55d2a2858aea6c78d199ecebeb99457719` | `@ABCJS.render`, `@ABCJS.renderWith`, `@ABCJS.eval`, `@ABCJS.evalWith` |
| LiaTemplates/AVR8js | `eb1d615e66eabb87f418551a59af4ec77925809c` | `@AVR8js.sketch`, `@AVR8js.control`, `@AVR8js.project`, `@AVR8js.asm` |

## lia-globalquiz: vollständige Standards mit lokalen Ausnahmen

| Makro / Option | Bedeutung und Priorität |
| --- | --- |
| `@global(data-solution-button=3 data-hint-button=2)` | Standards ab dieser Position für alle folgenden Quizze. Lokale Attribute gewinnen. |
| `@globalforced(data-hint-button=4)` | Erzwungene Werte ab dieser Position überschreiben auch lokale Quizattribute. |
| Weitere Aufrufe | Ändern nur genannte Schlüssel; normale Standards heben erzwungene Werte nicht auf. Ein späteres `@globalforced` ersetzt den erzwungenen Wert desselben Schlüssels. |
| Beliebige `data-*` | Attribute, Flags und zitierte Werte sind möglich, etwa `data-randomize` und `data-text-solved="Gut begründet"`. Das bedeutet zunächst DOM-Weitergabe an Laufzeit-Templates. |
| `data-solution-button`, `data-hint-button` | Zusätzlich nachgebildete native Bedienung: Zahlen für Fehlprüfungen; `false`, `off`, `disabled` für dauerhaft verborgen. |
| `@Global.version` | Diagnose des geladenen Bundles; kein Lerninhalt. |

Vorrang: `@global < lokaler Quizkommentar < @globalforced`. Makros als eigene Körperzeilen platzieren. Beim Kursentwurf gemeinsame Hinweis- und Lösungsregeln vorbereiten und lokale Differenzierung mitplanen.

**Parsergrenze:** `data-randomize`, `data-score` und `data-max-trials` müssen weiterhin lokal im Quizkommentar stehen, damit LiaScript selbst sie auswertet. Ein global ergänztes Attribut ändert den internen Parserzustand nicht. Auch ein vom Core aufgrund eines höheren lokalen Buttonwerts noch nicht erzeugter Button lässt sich nicht durch einen niedrigeren globalen Wert vorzeitig zeigen. Allgemeine `data-*`-Weitergabe ist keine Garantie beliebiger nativer Wirkung.

Belege: MINT-the-GAP/lia-globalquiz, [README.md, Zeilen 11–27](https://github.com/MINT-the-GAP/lia-globalquiz/blob/ea2e0b5608e8d0c08ddde859900474174e3e02e5/README.md#L11-L27) (Makros), [Zeilen 32–59](https://github.com/MINT-the-GAP/lia-globalquiz/blob/ea2e0b5608e8d0c08ddde859900474174e3e02e5/README.md#L32-L59) (Position) und [Zeilen 104–140](https://github.com/MINT-the-GAP/lia-globalquiz/blob/ea2e0b5608e8d0c08ddde859900474174e3e02e5/README.md#L104-L140) (Priorität, Werte, Grenzen).

## lia-timer: Hinweise und Lösungen zeitlich freigeben

Keine `@timer`-Makros erfinden. Die vollständige öffentliche Oberfläche besteht aus diesen Attributen im Kommentar unmittelbar vor dem Quiz:

| Attribut | Werte / Vorgabe |
| --- | --- |
| `data-solution-timer` | Dauer bis zur Lösung; ohne Attribut kein Lösungstimer |
| `data-solution-timer-start` | `immediate` (Vorgabe), `oncheck`, `onclick` |
| `data-solution-timer-badge` | `on` (Vorgabe), `off` |
| `data-solution-timer-start-label` | Freier Buttontext; Vorgabe `Start timer` |
| `data-hint-timer` | Dauer bis zum Hinweis; unabhängig vom Lösungstimer |
| `data-hint-timer-start` | `immediate` (Vorgabe), `oncheck`, `onclick` |
| `data-hint-badge` | `on` (Vorgabe), `off`; genau diese Schreibweise |
| `data-hint-timer-start-label` | Freier Buttontext; Vorgabe `Start timer` |

Zeitformate: Sekunden als `90`, `30s`, `30sec`; Minuten als `2min`, `2m`; Stunden als `1h`, `1hr`; kombiniert `1min 30s`; `m:ss` wie `1:30`; Millisekunden als `500ms`. `immediate` beginnt beim Laden der Folie, `oncheck` beim ersten Prüfen. `onclick` bietet einen Startbutton und verbirgt den Prüfbutton bis zum Start. Hinweistimer mit vorhandenen `[[?]]`-Hinweisen kombinieren. Bei selbstständigen Übungsphasen beide Timer und unterschiedliche Freigabezeiten mitdenken; ein Freigabetimer ist kein hartes Bearbeitungszeitlimit.

Bei Kombination mit globalen Buttonregeln die tatsächliche Erreichbarkeit von Hinweis und Lösung prüfen. Die Timer-Dokumentation belegt keine pauschale Prioritätsregel gegenüber Freeze-Send oder weiteren Button-Plugins.

Belege: MINT-the-GAP/lia-timer, [README.md, Zeilen 36–52](https://github.com/MINT-the-GAP/lia-timer/blob/4fde4c52cab2e1ea49e36b22d50d1cf4844e249b/README.md#L36-L52), [Zeilen 54–153](https://github.com/MINT-the-GAP/lia-timer/blob/4fde4c52cab2e1ea49e36b22d50d1cf4844e249b/README.md#L54-L153) und [Zeilen 162–175](https://github.com/MINT-the-GAP/lia-timer/blob/4fde4c52cab2e1ea49e36b22d50d1cf4844e249b/README.md#L162-L175).

## lia-resetter: erneutes Üben vollständig vorbereiten

| Makro | Syntax und Wirkung |
| --- | --- |
| `@resetter` | Genau einmal als eigene Zeile direkt nach jedem zurücksetzbaren Quiz. Setzt nativen Status und unterstützten Widgetzustand zurück. |
| `@ResetterRekonstruktion` | Beispielsweise ``@ResetterRekonstruktion(`board-id;2x-1;0.1`)``: Board-ID, Zielterm, Toleranz; benötigt Coordinate-Board und passende Funktionsschar. Danach ebenfalls `@resetter`. |
| `@ResetterReconstruction` | Englischer Alias desselben Rekonstruktionsmakros mit identischen Argumenten. |
| `@Resetter.version` | Bundleversion für Diagnose. |

Für Übungskurse den Einzelreset bei passenden Quizfamilien von Anfang an vorsehen: native Auswahl-, Matrix-, Text-, Lückentext- und Generic-Quizze; Kachel-, Kachelfolge- und KachelfolgeN-Quizze; Orthographie, Orthographietext, Diktat; alle vier Bruchquizvarianten; beide Textmarker-Quizvarianten sowie die in der README belegten Coordinate-Quizfamilien. Aus dieser Liste keine ungeprüfte Zusage für andere interaktive Templates ableiten.

Bei Coordinate stellt der Reset auch Boardausschnitt, Größe, Makroobjekte, DGS-Konstruktionen, Schar- und Reglerwerte sowie Register wieder her. Pro Abschnitt darf nur **ein zurücksetzbares Coordinate-Quiz dieselbe Board-ID** verwenden. Drop-/Kachelquizze und andere Quiztypen benötigen im unveränderten LiaScript-Core getrennte `##`-Abschnitte für verlässlichen Einzelreset. Der in der README genannte Core-Patch ist nicht im Template-Bundle enthalten.

Die eigenen Rekonstruktionsnamen brauchen das Präfix `Resetter`; `@Rekonstruktion` / `@Reconstruction` gehören zu lia-coordinate. Für den Einzelreset bei Rekonstruktionen ist nur die Kombination des eigenen
Makros mit `@resetter` belegt (README Z. 128–139, 250, 619–633). Das gilt
auch bei deutschen und englischen Optionsvarianten von Coordinate. Verwende
diese ohne Resetter-Zusatz. Der alte Resetter-Tag `1.0.0` enthält noch kollidierende Namen; für diese API den oben geprüften Commit verwenden. Kachel und Coordinate jeweils aus genau **einer** Variante importieren, nicht gleichzeitig aus `main` und `Proposal`. Die README beschreibt Geometriequizze auf `Proposal`; vor Branchwahl den tatsächlich gepinnten Coordinate-Stand anhand seiner eigenen Referenz prüfen. Benötigte Fachtemplates und JSXGraph direkt importieren. Interne Makros mit abschließendem `_` nicht von Hand aufrufen.

Belege: MINT-the-GAP/lia-resetter, [README.md, Zeilen 21–104](https://github.com/MINT-the-GAP/lia-resetter/blob/15cd02359cccd42aa8e48c232332be9c076115ce/README.md#L21-L104) (Definitionen), [Zeilen 126–253](https://github.com/MINT-the-GAP/lia-resetter/blob/15cd02359cccd42aa8e48c232332be9c076115ce/README.md#L126-L253) (Migration, Importe, Grenzen), [Zeilen 539–558](https://github.com/MINT-the-GAP/lia-resetter/blob/15cd02359cccd42aa8e48c232332be9c076115ce/README.md#L539-L558) (Rekonstruktion) und [Zeilen 610–634](https://github.com/MINT-the-GAP/lia-resetter/blob/15cd02359cccd42aa8e48c232332be9c076115ce/README.md#L610-L634) (Platzierung).

## lia-freeze-v2: Punkte, Abgabe, Auswertung und Prüfung

| Makro / Option | Bedeutung und Vorgabe |
| --- | --- |
| `@Abgabe` | Auf der Abschlussfolie: Name, Linkerstellung, Kopieren; nach Freeze außerdem PDF-Druck. |
| `@Auswertung` | Auswertung des eingefrorenen Bearbeitungsstands am Kursende. Ohne Zusatzflags keine dadurch angeforderte Zusatzprotokollierung. |
| `@Auswertung(F12;Tab;Time;Send)` | Vier Optionen einzeln und mit Semikolon kombinierbar; nach Bedarf auswählen. |
| `F12` | Technische Tastatur-/Viewportsignale. Keine sichere Feststellung geöffneter Entwicklertools, kein Punkteabzug. |
| `Tab` | Technische Fokus-/Sichtbarkeitssignale; bestätigte eigene MathPath-Explain-Overlays werden eng begrenzt ausgenommen. |
| `Time` | Bearbeitungsminuten je Folie in der Auswertung. |
| `Send` | Live-Prüfen protokolliert neutral, verbirgt Korrektheitsfeedback und Auflösen; Bewertung beim Erzeugen des Freeze-Links. Lernenden-Prüfklicks werden je Aufgabe gezählt. |
| `@ADetails(2;Grammatik,Rechtschreibung)` | Nach dem Quiz: Punktwert, dann optionale kommaseparierte Tags. README-Vorgabe für Punkte: `1`; explizite Werte für bewertete Aufgaben bevorzugen. |
| `@Exam(60)` | Dauer in Minuten auf eigener Einstiegsfolie. Erst Startbutton beginnt Countdown und Vollbildanfrage; bei Ablauf automatische Abgabe und Navigationssperre zur Abgabefolie. |

Bei bewerteten Kursen das komplette Paket aus Aufgabenpunkten, Tags, Abgabe und Auswertung mitdenken. `Send` passt zu einer verzögerten Prüfungsauswertung; für laufendes formatives Feedback die normale Variante verwenden. `@Exam` gehört zu einer gewählten Prüfungssituation und wirkt nur im Live-Modus. Eine abgelehnte Vollbildanfrage blockiert den Prüfungsstart nicht. F12-, Tab- und Vollbildsignale sind technische Hinweise, keine Schuldnachweise und ändern keine Quizpunkte. Die Benutzeroberfläche folgt der Kursangabe `language: de` (einschließlich regionaler Varianten); sonst Englisch.

Zusätzliche, im Quellparser belegte ADetails-Schreibweisen: Punkteschlüssel `point`, `points`, `be`, `punkt`, `punkte` mit `:` oder `=`; Tagschlüssel `tag` / `tags` mit `:` oder `=`; Punktwerte mit Dezimalpunkt oder Dezimalkomma; Teilwerte mit `|`, deren Summe den Punktwert bildet. Beispielsweise ``@ADetails(`points=1|2;tags=Begründen,Transfer`)``. Zahlen mit Einheit wie `1=BE` sind ebenfalls belegt. Nichtnegative endliche Werte werden erwartet; der erste gültige Punktwert gewinnt. Dies sind Parseroptionen, keine Zusage einer automatischen fachlichen Teilbewertung; Teilpunkte nicht unbesehen aus einem beliebigen Quiz ableiten. Die Kurzform mit explizitem Gesamtwert bleibt für gewöhnliche Aufgaben gut lesbar.

Der PDF-Export besucht und rendert alle Folien, wandelt Canvas-Inhalte für den Druck um und hängt die Auswertung mit aktuellen Lehrkraftkorrekturen an. Abgabe- und Bewertungsmarker gehören nach ihren Quizzen, nicht in die generierte native Buttonzeile. Die Demo-Imports sind kein allgemeines Kompatibilitätsversprechen für jede Kombination; alle tatsächlich verwendeten Fachtemplates direkt importieren und ihre Zustandsrestauration berücksichtigen.

Belege: MINT-the-GAP/lia-freeze-v2, [README.md, Zeilen 103–249](https://github.com/MINT-the-GAP/lia-freeze-v2/blob/2a54e085d3cb14ea4b5f62b6685a5e4ea2a01236/README.md#L103-L249) (öffentliche Makros), [Zeilen 251–274](https://github.com/MINT-the-GAP/lia-freeze-v2/blob/2a54e085d3cb14ea4b5f62b6685a5e4ea2a01236/README.md#L251-L274) (DOM- und Resetter-Wechselwirkung), [Zeilen 370–374](https://github.com/MINT-the-GAP/lia-freeze-v2/blob/2a54e085d3cb14ea4b5f62b6685a5e4ea2a01236/README.md#L370-L374) (`1=BE`) und [src/adetails-dom.ts, Zeilen 133–204](https://github.com/MINT-the-GAP/lia-freeze-v2/blob/2a54e085d3cb14ea4b5f62b6685a5e4ea2a01236/src/adetails-dom.ts#L133-L204) (erweiterte Punkt- und Tagoptionen, statisch geprüft).

## lia-board-mode: Tafelbedienung und modusspezifischer Inhalt

Direkter Import für auszuliefernde Kurse:

```text
import: https://raw.githubusercontent.com/MINT-the-GAP/lia-board-mode/main/README.md
```

`main` ist der dokumentierte Default-Branch. Der geprüfte Snapshot liegt bei
Commit `012f1565c41a0411f63f35b9ddf8db1ecab44847`. Die README nennt keine
externe Template- oder Bibliotheksabhängigkeit; der Import aktiviert die
Laufzeitfunktionen unmittelbar. SchulLia verwendet ihn deshalb als einmalige
Basis jedes neuen vollständigen `course`- und `weekly`-Kurses. Der Import
erzwingt weder ein `mode:`-Feld noch einen `@autoscrolling`-Aufruf.

| Oberfläche | Optionen / Verhalten |
| --- | --- |
| `@autoscrolling(off)` / `@autoscrolling(on)` | Auf dieser und folgenden Folien gültig bis zum nächsten Schalter. Vor dem ersten Aufruf `on`; jeder andere Wert als `off` gilt als `on`. |
| `<div data-lia-only="…">` | `slides`, `presentation`, `textbook` für modusspezifische Blöcke. |
| `<!-- horizontal-quiz -->` | Unmittelbar vor Single-/Multiple-Choice. Horizontal bei ausreichender Breite, bis 760 px Standardlayout. |
| `§:- ... -:§` | Blendet Autorennotizen nach dem LiaScript-Parsing in allen drei Kursmodi aus; kein Schutz vertraulicher Daten und kein Deaktivieren enthaltener Makros oder Skripte. |
| AA-Schriftsteuerung | Präsentationsmodus: 14–48 px, gespeichert; automatische Ausgangsanhebung auf 18/24/32 px gemäß Basisfont. |
| Breite / Werkzeugleisten | Rund 98,5 % Breite in Presentation und Slides; Header-Werkzeugleiste zunächst ausgeklappt, Header und TTS-Fußbereich einklappbar. |
| Presenter | `PageDown` vor, `PageUp` zurück, `.` / `B` Schwarzbild, `Escape` hebt Schwarzbild auf; automatisch aktiv. |
| Rückwärtsnavigation | Öffnet die vorige Folie am letzten Animationsschritt; Inhaltsverzeichnissprünge beginnen weiterhin bei Schritt null. |
| LiaScript-2.5.0-Kompatibilität | Begrenzt auf den dokumentierten Parserfehler bei späteren horizontalen Auswahlquizzen nach `@Auswertung(Send)`; verändert weder Autorendatei noch gespeicherte Quelle. |

Bei projizierten Kursen Schrift, Platzangebot, horizontale Auswahl und
Autoscrolling zusammen berücksichtigen. Direkte, alleinstehende
`@autoscrolling`-Schalter werden aus einer zugänglichen HTTP(S)-Kursquelle
positionsbezogen gelesen und wirken dadurch auch nach Alt-L-Neuladen oder beim
direkten Öffnen einer späteren, noch nie gerenderten Folie. Für Uploads,
dynamisch erzeugte Schalter oder nicht zuordenbare Quellen bleibt
`persistent: true` der Rückfall. Bei der Rückwärtsnavigation können an
Animationsschritte gebundene Skripte, Medien oder Narration erneut laufen. Bei
modusgebundenen Pflichtinhalten muss der benötigte Modus zugänglich sein.

Belege: MINT-the-GAP/lia-board-mode,
[README.md, Zeilen 31–59](https://github.com/MINT-the-GAP/lia-board-mode/blob/012f1565c41a0411f63f35b9ddf8db1ecab44847/README.md#L31-L59)
(Import und automatische Funktionen),
[Zeilen 61–123](https://github.com/MINT-the-GAP/lia-board-mode/blob/012f1565c41a0411f63f35b9ddf8db1ecab44847/README.md#L61-L123)
(Autorennotizen und Modusinhalte),
[Zeilen 125–186](https://github.com/MINT-the-GAP/lia-board-mode/blob/012f1565c41a0411f63f35b9ddf8db1ecab44847/README.md#L125-L186)
(Autoscrolling, Presenter und Implementierung) sowie
[Zeilen 188–234](https://github.com/MINT-the-GAP/lia-board-mode/blob/012f1565c41a0411f63f35b9ddf8db1ecab44847/README.md#L188-L234)
(horizontale Quizze und LiaScript-2.5.0-Kompatibilität).

## lia-DynFlex: flexible Mehrspaltenlayouts

Ein `<section class="dynFlex">` oder `<div class="dynFlex">` enthält `<div class="flex-child">`-Elemente. Es gibt keine öffentlichen DynFlex-Makros.

| Containerattribut | Vorgabe / Zweck |
| --- | --- |
| `data-gap` | `20px`, Abstand; bloße Zahl wird als Pixelwert behandelt |
| `data-hit` | `22px`, Trefferfläche des Größenreglers |
| `data-basis` | `25%`, Ausgangsbreite |
| `data-min` | `10%`, minimale Breite |
| `data-max` | `100%`, maximale Breite |
| `data-store` | Optionaler eigener Schlüssel für gespeicherte Spaltenbreiten |

Vergleichsdarstellungen, Material neben Aufgaben und parallele Teilaufgaben als konkrete Layoutoptionen vorbereiten. Leerzeilen zwischen Quizblöcken erhalten getrennte Prüfbuttons; die Spaltenhülle erzeugt keine zusätzliche fachliche Quizart. Bei höchstens 420 px Viewportbreite **oder** höchstens 599 px Containerbreite wechselt das Layout auf eine Spalte und blendet Resize-Griffe aus. Gespeicherte oder explizite Breiten bleiben erhalten und gelten nach dem Verbreitern wieder. Mit Resetter gelten dessen Abschnittsgrenzen weiterhin; ein `flex-child` ersetzt keine erforderliche neue `##`-Folie.

Belege: MINT-the-GAP/lia-DynFlex, [README.md, Zeilen 37–64](https://github.com/MINT-the-GAP/lia-DynFlex/blob/7e0b6f82810551b9499e68752b9cbf2edfc72b5b/README.md#L37-L64), [Zeilen 114–147](https://github.com/MINT-the-GAP/lia-DynFlex/blob/7e0b6f82810551b9499e68752b9cbf2edfc72b5b/README.md#L114-L147), [Zeilen 181–250](https://github.com/MINT-the-GAP/lia-DynFlex/blob/7e0b6f82810551b9499e68752b9cbf2edfc72b5b/README.md#L181-L250) und [src/flex.ts, Zeilen 130–135](https://github.com/MINT-the-GAP/lia-DynFlex/blob/7e0b6f82810551b9499e68752b9cbf2edfc72b5b/src/flex.ts#L130-L135).

## lia-annotation: handschriftliche Tafelarbeit

Nach Import steht eine Toolbar für Cursor, Stift, Radierer, Undo, Redo, Annotationen ein-/ausblenden und manuelles Koordinatensystem-Platzieren zur Verfügung. Der Stift bietet zehn Farben, 1–24 px Breite und 10–100 % Deckkraft; der Radierer 4–80 px und Löschen aller Striche der aktuellen Folie. Keine erfundenen `@annotation`- oder `@pen`-Makros verwenden.

Bei Rechenwegen und Tafelbesprechungen die Annotation früh mitdenken. Für OCR-Rechteckauswahl und Übernahme ins nächste Antwortfeld zusätzlich lia-canvas-ocr direkt importieren. Erkannter Text wird als LaTeX eingefügt und erhält eine TeX-Vorschau. Skizzierte Achsen können nach Bestätigung in ein DGS-System überführt werden; dieser Erkennungsweg ist experimentell. JSXGraph beziehungsweise lia-coordinate muss für das interaktive Board vorhanden sein; ohne erreichbare JSXGraph-Laufzeit entsteht eine statische Achsen-Vorschau.

Die dokumentierte Integrations-API unter `window.__LIA_ANNOTATION__` umfasst `setVisible(bool)`, `toggleVisible()`, `exportState()`, `importState(state)`, `exportFreezeState()`, `importFreezeState(state)`, `hasFreezeData()`, `setReadOnly(true|false|null)`, `clearSlide()` und `clearAllSlides()`. `null` beim Schreibschutz bedeutet automatische Erkennung. Zusätzlich exportiert der geprüfte Quellcode `isOcrAvailable`, `recognizeLatestAnnotationText`, `submitOcrTextToNearestQuiz`, `transferToNearestQuiz`, `startDgsPlacementMode`, `refresh`, `getStore` und `getSlideKey`. Das sind Integrationshooks, keine weiteren Kursmakros; gewöhnliche Kursgenerierung nutzt den Import und die Toolbar.

Belege: MINT-the-GAP/lia-annotation, [README.md, Zeilen 56–103](https://github.com/MINT-the-GAP/lia-annotation/blob/0cad0d59c6a2192e753b296dd7ce667ad777c070/README.md#L56-L103), [Zeilen 119–162](https://github.com/MINT-the-GAP/lia-annotation/blob/0cad0d59c6a2192e753b296dd7ce667ad777c070/README.md#L119-L162) und [src/api.ts, Zeilen 978–1004](https://github.com/MINT-the-GAP/lia-annotation/blob/0cad0d59c6a2192e753b296dd7ce667ad777c070/src/api.ts#L978-L1004).

## lia-navigation: gegliedertes Inhaltsverzeichnis

Der Import aktiviert einen ein-/ausklappbaren hierarchischen Navigationsbaum mit Lesezeichen, Hervorhebung der aktuellen Folie, Ebenengestaltung und gespeichertem Zustand. Die gepinnte README definiert keine öffentlichen Kursmakros oder Autor-Konfigurationsattribute. Für längere, gegliederte Kurse mitdenken; die Überschriftenhierarchie bleibt die strukturelle Grundlage. Keine `@navigation(...)`-Optionen erfinden und aus diesem Template keine Portal-, Geheimfolien- oder Zugangssperren-API ableiten.

Beleg: MINT-the-GAP/lia-navigation, [README.md, Zeilen 1–44](https://github.com/MINT-the-GAP/lia-navigation/blob/488ff6d670f9bd5a2291411a884c118adc72a3e3/README.md#L1-L44).

## ABCjs: Musik anzeigen, hören und bearbeiten

| Makro | Verwendung |
| --- | --- |
| `@ABCJS.render` | An der öffnenden `abc`-Codezaunzeile: Noten und Wiedergabe mit Vorgaben |
| `@ABCJS.renderWith(...)` | An derselben Stelle, mit HTML-artigen Attributen, etwa `channel="10" audio="true" notes="false"` |
| `@ABCJS.eval` | Eigene Zeile nach dem geschlossenen `abc`-Codeblock; editierbare, ausführbare Komposition |
| `@ABCJS.evalWith(...)` | Editorvariante mit denselben Optionen, etwa `autoplay="false"` |

| Option | Bedeutung / dokumentierte Vorgabe |
| --- | --- |
| `audio` | Audiosteuerung anzeigen; `true` |
| `autoplay` | Sofortiger Wiedergabestart; deaktiviert |
| `channel` | MIDI-Kanal; `10` bedeutet Percussion |
| `debug` | Visuelle ABCJS-Debugdarstellung für Boxen und Raster |
| `notes` | Noten anzeigen; aktiviert; `false` ermöglicht reine Hördarstellung |
| `program` | MIDI-Instrumentnummer, falls nicht im ABC-Text gesetzt |
| `responsive` | Responsive Notendarstellung aktiviert; `false` führt auf kleinen Bildschirmen zu Scrollbalken |
| `tablature` | Tabulatur-Konfigurationsobjekte; README-Beispiel mit Instrument `violin` und Stimmung `G,`, `D`, `A`, `e` |
| `voicesOff` | Melodie stummschalten, Begleitung/Metronom und Animation beibehalten |
| `chordsOff` | Akkordsymbole nicht vertonen; Metronom bleibt möglich |
| `stereo` | Stereopanorama; Vorgabe `false` |

Alle Optionen können zusätzlich als `% option: wert` im ABC-Text gesetzt werden; solche Kommentare überschreiben Makroeinstellungen. Die README-Editorprobe ist eine Beispielkonfiguration, keine Defaulttabelle (`program: 60` und `stereo: true` dort nicht zu universellen Vorgaben erklären). Beim Musikunterricht Notenansicht, Hörvariante ohne Noten, Instrumentierung, Stimmen-/Akkordisolierung und eigenen ABC-Editor als unterschiedliche didaktische Möglichkeiten vorbereiten. Tabulatur-Unteroptionen sind im lokalen README-Ausschnitt nicht vollständig spezifiziert; für neue Instrumentkonfigurationen die verlinkte primäre ABCjs-Dokumentation gezielt prüfen.

Belege: LiaTemplates/ABCjs, [README.md, Zeilen 20–35](https://github.com/LiaTemplates/ABCjs/blob/385c4c55d2a2858aea6c78d199ecebeb99457719/README.md#L20-L35), [Zeilen 79–87](https://github.com/LiaTemplates/ABCjs/blob/385c4c55d2a2858aea6c78d199ecebeb99457719/README.md#L79-L87), [Zeilen 132–222](https://github.com/LiaTemplates/ABCjs/blob/385c4c55d2a2858aea6c78d199ecebeb99457719/README.md#L132-L222) und [Zeilen 224–238](https://github.com/LiaTemplates/ABCjs/blob/385c4c55d2a2858aea6c78d199ecebeb99457719/README.md#L224-L238).

## AVR8js: Arduino- und Assembly-Experimente

| Makro | Argumente und Bindung |
| --- | --- |
| `@AVR8js.sketch` / `@AVR8js.sketch(container-id)` | Eigene Zeile nach einem C++-/Arduino-Codeblock; setzt den Dateinamen `sketch.ino`. Ohne ID werden sichtbare Wokwi-Elemente des Abschnitts gebunden. |
| `@AVR8js.control(element-id,attribut,min,max,startwert)` | Erzeugt einen Slider, der während der Simulation ein Sensorattribut verändert, etwa `temperature` eines DHT22. |
| `@AVR8js.project(container-id,datei1,datei2,…)` | Nach mehreren Codeblöcken. Dateinamen müssen in Blockreihenfolge passen; eine Datei muss `sketch.ino` heißen. Leeres erstes Argument erlaubt, zum Beispiel `@AVR8js.project( ,params.h,sketch.ino)`. Der geprüfte Makrokopf bietet neun Dateinamensargumente `@1` bis `@9`. |
| `@AVR8js.asm` / `@AVR8js.asm(container-id)` | AVR-Assembly mit GNU-Assembler; Startlabel `main` und `.global main`, Register über `#include <avr/io.h>`. |

Mehrere Experimente auf derselben Folie über eindeutige Container-IDs isolieren. Wokwi-Elemente werden über ihre `pin`-Attribute angeschlossen; `simulation-time` zeigt optional die simulierte Zeit. Die README enthält LEDs und Taster (`color`, `pin`, `label`), 7-Segment (`digits`, `pin`), Buzzer, Neopixel-Matrix (`pin`, `cols`, `rows`) und SSD1306-Beispiele sowie Arduino-Mega/-Uno/-Nano-, DHT22-, LCD1602-, Membrane-Keypad-, Neopixel-, Potentiometer-, Widerstands-, Rotary-Dialer- und Servo-Webkomponenten. Bloß dargestellte Komponenten sind kein Beleg für vollständige elektrische Simulation oder jede denkbare Pinoption. Weitere Komponentenattribute müssen in der jeweiligen Primärdokumentation geprüft werden.

Für Informatik-/Technikkurse Serial-I/O, editierbaren Sketch, getrennte Headerdateien, zugeordnete Ein-/Ausgabeelemente, Sensor-Slider und Assembly als passende Ausbaustufen mitdenken. Der geprüfte README-Stand ist Version `0.4.0`. Die Kompilierung nutzt den externen Wokwi-Builddienst; keine uneingeschränkte Offlinefähigkeit behaupten. Häufige Bibliotheken werden automatisch angefordert, weitere stehen zeilenweise in einer Projektdatei `libraries.txt`. Verdrahtung und Attribute für das konkret eingesetzte Wokwi-Element in der aktuellen README prüfen; die große Komponentenliste ist keine Freigabe beliebiger Pin- oder Sensoroptionen.

Belege: LiaTemplates/AVR8js, [README.md, Zeilen 1–35](https://github.com/LiaTemplates/AVR8js/blob/eb1d615e66eabb87f418551a59af4ec77925809c/README.md#L1-L35) (Version und Makrokopf), [Zeilen 219–393](https://github.com/LiaTemplates/AVR8js/blob/eb1d615e66eabb87f418551a59af4ec77925809c/README.md#L219-L393) (Sketch, Projekt, Bibliotheken und Assembly), [Zeilen 394–670](https://github.com/LiaTemplates/AVR8js/blob/eb1d615e66eabb87f418551a59af4ec77925809c/README.md#L394-L670) (Verdrahtung und Steuerung) und [Zeilen 672–1831](https://github.com/LiaTemplates/AVR8js/blob/eb1d615e66eabb87f418551a59af4ec77925809c/README.md#L672-L1831) (Komponentenbeispiele und Boards).

## lia-flashcards

`import: https://raw.githubusercontent.com/MINT-the-GAP/lia-flashcards/7f7a72f35ceabfd6f53c2d551b92a37cfab6a19e/README.md`

Setze `@BeginStapel(stapel-id, Titel)` hinter vier öffnende Backticks und
`@EndStapel` vor die vier schließenden Backticks. Führe jede Karte mit
`@BeginKarte(karten-id)` ein, wechsle mit `@MitteKarte` zur Rückseite und
schließe sie mit `@EndKarte`. Stapel-IDs sind im Kurs eindeutig, Karten-IDs
im jeweiligen Stapel. Verwende Buchstaben, Ziffern, Bindestriche oder
Unterstriche.

Für eine Wendekarte stehen Frage und Antwort auf gegenüberliegenden Seiten.
Für automatische Prüfung setze ein natives LiaScript-Quiz auf die Vorderseite
und die Musterlösung auf die Rückseite. Mehrere native Quizze behalten ihre
eigenen Prüfschaltflächen. Für algebraisch gleichwertige Antworten importiere
Algebrite zusätzlich direkt und setze den Prüfer unter das native Antwortfeld.
Markdown, LaTeX, Bilder und Audio lassen sich auf den Karten einsetzen.

| In der Demo belegte Quizform | Platzierung und Prüfung |
|---|---|
| Begriffs- und Zahleneingabe (`[[…]]`) | Eingabe auf der Vorderseite; Rechenweg oder Erklärung hinter `@MitteKarte`. |
| Gleichwertige Terme oder Zahlenbereiche | `@Algebrite.check` oder `@Algebrite.check_margin` direkt unter der nativen Eingabe. |
| Einfachauswahl und Mehrfachauswahl | Radiooptionen `[(X)]`/`[( )]` oder Checkboxen `[[X]]`/`[[ ]]`. Geeignet, wenn die Lernhandlung tatsächlich das Auswählen ist. |
| Mehrere native Teilquizze auf einer Karte | Jede Teilaufgabe hat ihren eigenen Prüfknopf. Die Rückseite bündelt die Lösungen. Die Karte wendet sich nach der letzten geprüften Teilaufgabe. |

Die Demo zeigt außerdem eine Bearbeitungsabfolge mit ausführbarem
Code auf der Vorderseite und einem nativen Quiz auf der Rückseite.
[Aufgaben- und Auswahlformen, Demo.md, Zeilen 152–229](https://github.com/MINT-the-GAP/lia-flashcards/blob/7f7a72f35ceabfd6f53c2d551b92a37cfab6a19e/Demo.md#L152-L229),
[Code und Quiz, Zeilen 231–257](https://github.com/MINT-the-GAP/lia-flashcards/blob/7f7a72f35ceabfd6f53c2d551b92a37cfab6a19e/Demo.md#L231-L257).

Offene Karten erscheinen in weiteren Durchgängen. Der Lernstand gehört zur
Kursadresse und Stapel-ID und wird im jeweiligen Browser gespeichert.
Bei geänderter Quizantwort auch die Musterlösung der Karte aktualisieren,
denn die Rückseite ist für die Erkennung geänderter nativer Karten maßgeblich.
Für vorhandene Kurse dokumentiert die README außerdem
`@Stapel`, `@Karte`, `@Aufgabe`, `@Antwort`, `@Karteikarten`,
`@Loesung` und `@Musterloesung`.

Siehe [Stapel, Karten und native Quizze, Zeilen 228–305](https://github.com/MINT-the-GAP/lia-flashcards/blob/7f7a72f35ceabfd6f53c2d551b92a37cfab6a19e/README.md#L228-L305), [Medien und IDs, Zeilen 307–331](https://github.com/MINT-the-GAP/lia-flashcards/blob/7f7a72f35ceabfd6f53c2d551b92a37cfab6a19e/README.md#L307-L331), [Lernstand, Zeilen 418–439](https://github.com/MINT-the-GAP/lia-flashcards/blob/7f7a72f35ceabfd6f53c2d551b92a37cfab6a19e/README.md#L418-L439) und [ältere Makros, Zeilen 473–475](https://github.com/MINT-the-GAP/lia-flashcards/blob/7f7a72f35ceabfd6f53c2d551b92a37cfab6a19e/README.md#L473-L475).
