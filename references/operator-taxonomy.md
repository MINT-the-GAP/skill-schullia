# Imperative Operatoren

## Vertrauensmodell

Halte drei Befundarten auseinander:

- `metadata_tag`: ausdrücklich im LiaScript-Header deklariert
- `body_pattern`: aus der formulierten Aufgabenaufforderung abgeleitet
- `bold_imperative_candidate`: nur typografisch erkannter Kandidat

Bewahre Metatag und Wortlaut getrennt. Überschreibe einen Konflikt wie
`tags: …, Angeben` gegenüber „Fülle … aus“ nicht stillschweigend. Berichte
beide Befunde und lies den Originalausschnitt.

## Normalisierung

Verwende [`operator-taxonomy.json`](operator-taxonomy.json) ausschließlich zur
sprachlichen Normalisierung, beispielsweise:

- „Gib … an“ → `angeben`
- „Wähle … aus“ → `auswaehlen`
- „Ordne … zu“ → `zuordnen`
- „Stelle … dar“ → `darstellen`
- [„Lies … ab“](https://github.com/MINT-the-GAP/Wochenaufgabe/blob/74da9e0da89d69ee00e9dddc97e395be2d8b9cff/5/Mathematik/Lia5_03.md#L145) → `ablesen`
- [„Ziehe“](https://github.com/MINT-the-GAP/Aufgabensammlung/blob/f88a7ef888b3c8ee2f9d225d55e54a23dcad9eab/02_Geometrie/02_Koordinatensystem/Aufgabe_0017.md#L57-L93) → `ziehen`
- [„Erzeuge“](https://github.com/MINT-the-GAP/Aufgabensammlung/blob/f88a7ef888b3c8ee2f9d225d55e54a23dcad9eab/02_Geometrie/04_Rechtecke/Aufgabe_0039.md#L56-L63) → `erzeugen`

Erweitere Alias- und Musterlisten nur mit überprüfbaren Belegen. Erhalte die
Oberflächenform im Vorkommnisdatensatz.

## Didaktische Einordnung

Leite Anforderungsbereiche oder kognitive Niveaus nicht allein aus dem Verb
ab. Verwende eine solche Einordnung nur, wenn eine konkrete Taxonomiequelle
vorliegt, und zitiere diese Quelle. Die aktuelle Datei enthält bewusst keine
pauschale AFB-Zuordnung.

## Rechercheworkflow

1. Suche Aufgaben mit `--operator <id>`.
2. Begrenze reale Aufgaben mit `--usage-context task-content`.
3. Lies `operator_declared`, `operator_detected`, `operator_basis` und
   `operator_confidence`.
4. Öffne den gepinnten Quellausschnitt vor einer endgültigen Klassifikation.
