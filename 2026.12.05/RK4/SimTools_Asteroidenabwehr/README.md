# SimTools – Asteroidenabwehr

Die Projektstruktur trennt Physik, Werte, Benutzeroberfläche und Programmstart.

## Projektdateien

| Datei | Inhalt |
|---|---|
| `main.py` | Startet das Qt-Fenster oder führt auf Wunsch die Physiktests aus. |
| `classes_functions.py` | `CelestialBody`, `AsteroidSettings`, Gravitationsbeschleunigung, adaptives RK4, ältere Euler-Cromer-Schnittstelle, Kollisionsprüfung und Impulse. |
| `values.py` | Konstanten (SI-Einheiten), Anfangswerte, Impulsstärken und 21 Asteroidenprofile (10 leichte, 10 schwere, 1 extremes). |
| `aniUI.py` | Alle Qt-Widgets und Matplotlib-Visualisierungen (Mehrfachabwehr, Pfeil, Zeitvorschau, Zoom, Verschieben und wählbares Wiedergabetempo). |
| `mainwindow.ui` | Mit Qt Designer editierbares Layout; muss neben `aniUI.py` liegen. |
| `tests/` | Kurze Tests der Physik und Nahbereichsberechnung. |
| `vergleich.py` | Reproduziert die beiden Tabellen zur Schrittweite. |

## Installation und Start

Alle Dateien gemeinsam entpacken. Im Projektordner ein Terminal öffnen.
Getestet mit Python 3.12 unter Linux. Empfohlen wird eine eigene virtuelle Umgebung.

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### macOS und Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Die erste Berechnung läuft vor dem Öffnen des Fensters. Bei mehreren Asteroiden
kann die Neuberechnung einige Zeit dauern. Das Startprofil „Leicht 03“ trifft
die Erde ohne Abwehr ungefähr an Tag 280. Der Regler steht anfangs auf Tag 20.
Für eine Abwehr zuerst Zeitpunkt, Richtung und Impuls einstellen, dann
„Abwehr hinzufügen“ und „Play“ wählen. Die Pfeiltasten am Zeitregler
ändern den Eingriffszeitpunkt in Schritten von 30 Minuten.

## Tests und Vergleichsrechnungen

Im aktivierten Python-Umfeld (unter Windows entsprechend den Interpreter
aus dem Startbefehl verwenden):

```bash
python main.py --test
python vergleich.py
```

Der erste Befehl prüft unter anderem die Schrittweiten, den ersten Kontakt,
die Verschmelzung und die Nahbereichsintervalle. Der zweite berechnet sieben
vollständige Läufe und benötigt daher länger. Die GUI verwendet immer RK4.

- Euler-Cromer: „Leicht 03“, ohne Abwehr, adaptive Unterzeitschritte bei
  Grundschrittweiten von 60, 30 und 15 Minuten. Der separate historische
  Aufruf `simulate_system` rechnet mit festen Schritten und liefert andere Werte.
- RK4: dasselbe Profil mit einem Impuls von 7 × 10¹¹ N·s am Tag 250,625
  bei 180° am Regler. Grundschrittweiten von 60, 30, 15 und 7,5 Minuten.
  Die Differenzen beziehen sich auf den vorherigen Lauf desselben Verfahrens.

Beide Vergleiche verwenden die nachstehenden Abstandsgrenzen. Außerhalb
der Nahbereiche gilt jeweils die gewählte Grundschrittweite. Die kleinsten
gespeicherten Abstände sind keine kontinuierlichen Minima.

## Adaptive Physik und Zeitlupe

Die GUI nutzt `simulate_trajectory` in `classes_functions.py` mit einer
Grundschrittweite von 1800 s (30 Minuten). In Erdnähe werden klassische RK4-Schritte für alle
aktiven Körper mit kleineren Unterzeitschritten ausgeführt. Die Positionen werden zusammen mit
ihren Zeitstempeln gespeichert. Eine Vorhersage der relativen Strecke verhindert,
dass die Simulation einen Nahbereich in einem großen Schritt überspringt.

| Mittelpunktabstand | maximale Schrittweite |
|---|---:|
| außerhalb 300.000 km | 1800 s |
| bis 300.000 km | 60 s |
| bis 50.000 km | 10 s |
| bis 10.000 km | 1 s |

Die Schwellen stehen in `ADAPTIVE_STEPS` in `values.py`. Schritte können bereits
vor dem Erreichen einer Distanzgrenze verkürzt werden und werden zusätzlich
an den Grenzen der Grundschritte und beim ersten Oberflächenkontakt unterteilt. Die Katalogwerte wurden für das Modell als Beispielbahnen hinterlegt.
Bei veränderten Massen, Radien oder mehreren gleichzeitig simulierten Körpern
kann sich ihr tatsächlicher Kollisionsverlauf unterscheiden.

Die Darstellung verwendet die berechneten Zustände und interpoliert nur noch
zwischen benachbarten, in Erdnähe eng aufeinanderfolgenden Physikwerten. Der
historische Solver `simulate_system` bleibt für ältere Skripte und Vergleichstests
erhalten; die GUI verwendet ihn nicht mehr.

## Bedienelemente

- **Close-up: An/Aus** rechts neben Tempo. Standard ist An. Aus deaktiviert
  die Nahkamera und die automatische Zeitlupe, aber nicht die adaptive Physik.
  Der Schalter funktioniert auch während der Wiedergabe.
- **Abbruch bei Aufschlag: An/Aus** in der Zeile darüber neben Stop. Standard
  ist An. Ein Wechsel berechnet den Verlauf neu; Play beginnt wieder am Start.
- Beide Widgets sind in `mainwindow.ui` gespeichert und behalten ihre kompakte
  Größe. Die Seitenleisten bleiben unverändert.
- `CLOSEUP_DISTANCE` (in Metern) steuert nur die automatische Nahkamera und
  ist unabhängig von `ADAPTIVE_STEPS`.
- Die Winkel der beiden Drehregler werden mit `(270 - angle) % 360` in
  mathematische Winkel umgerechnet: 0° unten, 90° links, 180° oben, 270° rechts.
  Die gespeicherten Abwehraktionen werden beim Aufruf der Physik ebenfalls
  umgerechnet. Die ältere physikalische API verwendet weiterhin mathematische Winkel.

## Aufschlagmodell

Bei Abbruch An endet die Rechnung beim ersten Oberflächenkontakt. Bei Aus
werden die Körper vollständig unelastisch vereinigt. Der massereichere Körper
behält seinen Radius, erhält die Masse des anderen und seine Geschwindigkeit
ändert sich um `delta_v = m_klein/(m_gross+m_klein) * (v_klein - v_gross)`.
Aufgenommene Körper werden aus der weiteren Gravitation entfernt; spätere
Abwehraktionen auf diese Körper werden ignoriert. Andere Körper laufen weiter.

In der Nahansicht zeigen ein roter Stern und ein sich ausbreitender Ring den
Kontakt an. Der Ring ist rein schematisch, keine berechnete Druckwelle. Die
abgegebene Stoßenergie und die Geschwindigkeitsänderung des Empfängers werden
angezeigt. Die Bahn des Empfängers wird mit der neuen Geschwindigkeit und Masse
weiterberechnet. Außer beim planetengroßen Extremfall bleibt die Änderung der
Erdbahn aufgrund des enormen Massenunterschieds sehr klein. Eine Atmosphäre,
Krater, Fragmentierung, Rotation, Wärmeausbreitung oder eine realistische
Schadenssimulation sind nicht Bestandteil dieses Modells.

Die Impulsstärken sind didaktische Demonstrationswerte. Der vereinfachte
RK4-Solver ist kein Präzisionsmodell für planetare Missionen. Alle
Python-Skripte enthalten Docstrings.

## Automatische Szenario-Anzeige

Das Feld **Szenario (ohne Abwehr)** zeigt nach jeder Neuberechnung das
tatsächliche Ergebnis für den ausgewählten Asteroiden, bezogen auf die Erde:
- **Kollision**: Erdkontakt im berechneten Zeitraum.
- **Vorbeiflug**: Vollständig berechneter Verlauf ohne Erdkontakt oder anderen Kontakt.
- **Andere Kollision**: Kontakt mit einem anderen Körper statt der Erde.
- **Nicht bestimmbar**: Wegen eines vorherigen Aufschlags oder ungültiger Werte
  kann das Ergebnis für diesen Asteroiden nicht sicher bestimmt werden.

Bei Änderungen an Masse, Durchmesser, Richtung oder Geschwindigkeit steht
vorübergehend **Wird berechnet …** im Feld. Die Anzeige wird anhand der
**Referenzbahn ohne Abwehr** aktualisiert, nicht anhand späterer Abwehrimpulse.
Bei eigenen Asteroiden können `Kollision` und `Vorbeiflug` weiterhin als
Startwertvorlagen ausgewählt werden. Die Kollisionsvorlage verwendet jetzt eine
getestete RK4-Katalogbahn statt der früheren, irreführenden Demo-Werte.


## Grenzen des Modells

Die Sonne beginnt in Ruhe und wird wie die anderen Körper durch Gravitation beschleunigt.
Die Schrittweitensteuerung berücksichtigt nur Annäherungen an die Erde. Bei
anderen Körperpaaren, etwa einem Sonnenkontakt, kann die geradlinige Näherung
innerhalb eines Schrittes ungenauer sein. Extreme Testwerte können zu
numerischen Problemen führen, wenn ein RK4-Zwischenzustand nahezu identische
Mittelpunkte erreicht. Alle drei Abwehrarten sind idealisierte, einmalige
Impulse. Eine kontinuierliche Schubkraft wird nicht simuliert.
