# Geprüfte Aufgabenblöcke für die Aufgabensammlung

Die Beispiele sind Einfügeausschnitte. Sie dienen auch als Regressionstests.
Für eigenständige Sammlungsaufgaben kommt der [Sammlungskopf](../assets/schullia-collection-template.md)
mit einer einzigen H1 hinzu. Die H2 des Ausschnitts entfällt auf dieser Seite.
Für alle Beispiele müssen JSXGraph vor lia-coordinate sowie Freeze vor Mathpath
direkt eingebunden sein. Die Blöcke 1 bis 3 brauchen zusätzlich lia-DynFlex.
Die ersten beiden verwenden lia-resetter, der erste außerdem lia-timer. Die gewählten Zeiten,
BE und Toleranzen sind didaktische Entscheidungen. `Negative Zahlen`, `Gleichung`
und `Multiplikation` stehen in der gepinnten `lia-mathpath/Explain.md`.

### Parallele Rechenteile in der Sammlung

Verwende die [Blockvorlage](../assets/schullia-collection-multipart-block.md)
als Inhalt des Sammlungskopfs. Setze den gemeinsamen Arbeitsauftrag, etwa „Berechne die Polstellen der
gegebenen Funktionen.“, direkt vor `<section class="dynFlex">`. Verwende pro
Teil einen `<div class="flex-child">` mit Teilbuchstabe, Term, Eingabe und
Quizkette. Lasse die Spalten automatisch umbrechen. Siehe als strukturelles
Original [Aufgabe 0001 zu Grundrechenarten](https://github.com/MINT-the-GAP/Aufgabensammlung/blob/f88a7ef888b3c8ee2f9d225d55e54a23dcad9eab/01_Algebraische_Grundlagen/01_Grundrechenarten/Aufgabe_0001.md#L53-L120). Bei einem Wechsel von
Rechnen zu Begründen steht der neue Operator im betroffenen Kind.

## 1. Punkte ziehen

Ein gemeinsames Board steht vor den drei Eingaben. Die Aufgabe bleibt beim
Umbruch sichtbar. Als Vorbild dient
[Aufgabe 0017, Z. 57–93](https://github.com/MINT-the-GAP/Aufgabensammlung/blob/f88a7ef888b3c8ee2f9d225d55e54a23dcad9eab/02_Geometrie/02_Koordinatensystem/Aufgabe_0017.md#L57-L93).
Jeder Punkt erhält einen eigenen Namen. Das zweite Argument des Punktquiz ist
auch bei Standardsteuerung erforderlich, dann als `<!-- -->` in Backticks.

```markdown
## Aufgabe 1: Punkte mit negativen Koordinaten

@Koordinatensystem(`xmin=-5;xmax=5;ymin=-5;ymax=5;width=520;id=Ziel`)
@AchsenBeschriftung(`id=Ziel;xlabel=$x$;ylabel=$y$`)

<section class="dynFlex" data-columns="3">

<div class="flex-child">

**$a)\;\;$** **Ziehe** den Punkt $A$ auf $(-3\mid 2)$.

@ErzeugePunkt(`Ziel;A;-3;2`,`<!-- data-solution-timer="60s" data-solution-timer-start="oncheck" data-hint-button="1" -->`)
[[?]] Gehe vom Ursprung zuerst in Richtung der Abszisse.
[[?]] @Explain
****************
Gehe vom Ursprung $3$ Einheiten nach links und $2$ Einheiten nach oben. Dort liegt $A(-3\mid 2)$.
****************

@resetter

@ADetails(1=BE; Negative Zahlen, Punkt)

</div>

<div class="flex-child">

**$b)\;\;$** **Ziehe** den Punkt $B$ auf $(2\mid -4)$.

@ErzeugePunkt(`Ziel;B;2;-4`,`<!-- data-solution-timer="60s" data-solution-timer-start="oncheck" data-hint-button="1" -->`)
[[?]] Gehe vom Ursprung zuerst in Richtung der Abszisse.
[[?]] @Explain
****************
Gehe vom Ursprung $2$ Einheiten nach rechts und $4$ Einheiten nach unten. Dort liegt $B(2\mid -4)$.
****************

@resetter

@ADetails(1=BE; Negative Zahlen, Punkt)

</div>

<div class="flex-child">

**$c)\;\;$** **Ziehe** den Punkt $C$ auf $(-1\mid -3)$.

@ErzeugePunkt(`Ziel;C;-1;-3`,`<!-- data-solution-timer="60s" data-solution-timer-start="oncheck" data-hint-button="1" -->`)
[[?]] Gehe vom Ursprung zuerst in Richtung der Abszisse.
[[?]] @Explain
****************
Gehe vom Ursprung $1$ Einheit nach links und $3$ Einheiten nach unten. Dort liegt $C(-1\mid -3)$.
****************

@resetter

@ADetails(1=BE; Negative Zahlen, Punkt)

</div>

</section>
```

## 2. Koordinaten ablesen

Das gemeinsame Board zeigt drei feste Punkte. Die Eingaben folgen dem
[Original 0005, Z. 54–135](https://github.com/MINT-the-GAP/Aufgabensammlung/blob/f88a7ef888b3c8ee2f9d225d55e54a23dcad9eab/02_Geometrie/02_Koordinatensystem/Aufgabe_0005.md#L54-L135).
Hier werden für jeden Punkt beide Koordinaten verlangt. Die Klammern und der
Trennstrich gehören zum Material. Bei schmalem Platz brechen die drei
Eingabegruppen untereinander um.

```markdown
## Aufgabe 2: Drei Punkte ablesen

@Koordinatensystem(`xmin=-5;xmax=5;ymin=-5;ymax=5;width=460;id=Lesen`)
@AchsenBeschriftung(`id=Lesen;xlabel=$x$;ylabel=$y$`)
@Punkt(`Lesen;P;2;-3;fix`)
@Punkt(`Lesen;Q;-4;1;fix`)
@Punkt(`Lesen;R;-1;-2;fix`)

**Lies** jeweils die beiden Koordinaten **ab**.

<section class="dynFlex" data-columns="3">

<div class="flex-child">

**$a)\;\;$** $P($[[ 2 ]]$\mid$[[ -3 ]]$)$
[[?]] Lies zuerst die Abszisse an der waagerechten Achse ab.
[[?]] @Explain
****************
$P$ liegt zwei Einheiten rechts und drei unterhalb des Ursprungs. Es gilt $P(2\mid-3)$.
****************

@resetter

@ADetails(1=BE; Negative Zahlen, Koordinaten)

</div>

<div class="flex-child">

**$b)\;\;$** $Q($[[ -4 ]]$\mid$[[ 1 ]]$)$
[[?]] Beachte das Vorzeichen links vom Ursprung.
[[?]] @Explain
****************
$Q$ liegt vier Einheiten links und eine oberhalb des Ursprungs. Es gilt $Q(-4\mid1)$.
****************

@resetter

@ADetails(1=BE; Negative Zahlen, Koordinaten)

</div>

<div class="flex-child">

**$c)\;\;$** $R($[[ -1 ]]$\mid$[[ -2 ]]$)$
[[?]] Prüfe für beide Achsen, auf welcher Seite der Null du abliest.
[[?]] @Explain
****************
$R$ liegt eine Einheit links und zwei unterhalb des Ursprungs. Es gilt $R(-1\mid-2)$.
****************

@resetter

@ADetails(1=BE; Negative Zahlen, Koordinaten)

</div>

</section>
```

## 3. Graphen zeichnen

Pro Teilaufgabe bleiben Board, Werkzeuge, sichtbarer Vollbildauftrag und
Prüfung zusammen. Die ID ist je Board verschieden. Vorbild ist
[Aufgabe 0013, Z. 36–81](https://github.com/MINT-the-GAP/Aufgabensammlung/blob/f88a7ef888b3c8ee2f9d225d55e54a23dcad9eab/04_Funktionen/03_Lineare_Funktionen/Aufgabe_0013.md#L36-L81).
Für große Zeichenflächen eine Spalte vorsehen oder die Gruppen linear anordnen.
Bei sehr schmalen Containern unterstützt DynFlex den automatischen Umbruch.
Den tatsächlich sichtbaren Platz und die Vollbildansicht auf dem Gerät prüfen.
Die Coordinate-Rekonstruktion in diesem Beispiel bleibt ohne Einzelreset.
Auch an die Varianten mit Quizoptionen kein `@resetter` anhängen. Bei
benötigtem Einzelreset vor der Makrowahl die [eigene Resetter-API](template-course.md)
und ihre Voraussetzungen prüfen. Die beiden Wege sind getrennt.

```markdown
## Aufgabe 3: Geraden aus Funktionsgleichungen

<section class="dynFlex" data-columns="1">

<div class="flex-child">

@CoordinateSystem(`xmin=-5;xmax=5;ymin=-5;ymax=5;width=460;id=Ga`)
@AxisLabel(`id=Ga;xlabel=$x$;ylabel=$y$`)
@DGS(`Ga;tools=[910;920;930];restrictions=[400];viewmode=2d`)
@Vollbildnotiz(`Ga`,`**$a)\;\;$** **Zeichne** den Graphen der Funktion $f(x)=x+2$.`)

@Rekonstruktion(`Ga;x+2;0.1`)
[[?]] Setze zuerst null und dann eins für die Abszisse ein.
[[?]] @Explain
****************
Es gilt $f(0)=2$ und $f(1)=3$. Die Gerade verläuft durch $(0\mid 2)$ und $(1\mid 3)$.
****************

@ADetails(2=BE; Gleichung, Lineare Funktionen)

</div>

<div class="flex-child">

@CoordinateSystem(`xmin=-5;xmax=5;ymin=-5;ymax=5;width=460;id=Gb`)
@AxisLabel(`id=Gb;xlabel=$x$;ylabel=$y$`)
@DGS(`Gb;tools=[910;920;930];restrictions=[400];viewmode=2d`)
@Vollbildnotiz(`Gb`,`**$b)\;\;$** **Zeichne** den Graphen der Funktion $f(x)=-2x+1$.`)

@Rekonstruktion(`Gb;-2*x+1;0.1`)
[[?]] Setze zuerst null und dann eins für die Abszisse ein.
[[?]] @Explain
****************
Es gilt $f(0)=1$ und $f(1)=-1$. Die Gerade verläuft durch $(0\mid 1)$ und $(1\mid -1)$.
****************

@ADetails(2=BE; Gleichung, Lineare Funktionen)

</div>

<div class="flex-child">

@CoordinateSystem(`xmin=-5;xmax=5;ymin=-5;ymax=5;width=460;id=Gc`)
@AxisLabel(`id=Gc;xlabel=$x$;ylabel=$y$`)
@DGS(`Gc;tools=[910;920;930];restrictions=[400];viewmode=2d`)
@Vollbildnotiz(`Gc`,`**$c)\;\;$** **Zeichne** den Graphen der Funktion $f(x)=3x-2$.`)

@Rekonstruktion(`Gc;3*x-2;0.1`)
[[?]] Setze zuerst null und dann eins für die Abszisse ein.
[[?]] @Explain
****************
Es gilt $f(0)=-2$ und $f(1)=1$. Die Gerade verläuft durch $(0\mid -2)$ und $(1\mid 1)$.
****************

@ADetails(2=BE; Gleichung, Lineare Funktionen)

</div>

</section>
```

## 4. Form und Flächeninhalt gemeinsam prüfen

Ein kombiniertes Quiz bindet beide Anforderungen an dasselbe Objekt.
[Aufgabe 0039, Z. 52–73](https://github.com/MINT-the-GAP/Aufgabensammlung/blob/f88a7ef888b3c8ee2f9d225d55e54a23dcad9eab/02_Geometrie/04_Rechtecke/Aufgabe_0039.md#L52-L73)
zeigt diese Kombination. Das große Board bleibt auch mobil einspaltig.

```markdown
## Aufgabe 4: Ein Rechteck konstruieren

@CoordinateSystem(`xmin=-1;xmax=8;ymin=-1;ymax=8;width=500;id=Recht`)
@AxisLabel(`id=Recht;xlabel=$x$;ylabel=$y$`)
@DGS(`Recht;tools=[200;510;920]`)

**Konstruiere** ein Rechteck mit einem Flächeninhalt von $15$ Flächeneinheiten.

@GeometrieQuiz(`Recht;4;Konstruktion(offen;W90,W90,W90,W90;winkeltoleranz=1);Flaeche(15;0.05)`,`<!-- data-hint-button="1" data-solution-button="3" -->`)
[[?]] Suche zwei natürliche Zahlen mit dem Produkt 15.
[[?]] @Explain
****************
Eine Möglichkeit hat die Eckpunkte $(0\mid0)$, $(5\mid0)$, $(5\mid3)$ und $(0\mid3)$. Benachbarte Seiten stehen senkrecht aufeinander. Der Flächeninhalt beträgt $5\cdot3=15$ Flächeneinheiten.
****************

@ADetails(2=BE; Multiplikation, Rechteck)
```
