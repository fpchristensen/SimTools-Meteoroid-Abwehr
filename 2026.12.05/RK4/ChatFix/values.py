"""Konstanten, Anfangsbedingungen und Meteoroidenkatalog der Simulation.

Einheiten:
    - Masse in Kilogramm (kg)
    - Position, Radius und Durchmesser in Metern (m)
    - Geschwindigkeit in Metern pro Sekunde (m/s)
    - Zeit in Sekunden (s)
    - Impuls in Newtonsekunden (N·s)

METEOROIDEN_KATALOG enthält je zehn leichte und schwere Beispielbahnen,
die in der vorhandenen Euler-Cromer-Simulation einzeln ohne Abwehr
mit der Erde kollidieren. Die Zahlen der Abwehrmethoden dienen nur
der anschaulichen Simulation, nicht der Prognose realer Missionen.
"""

a_Ellipse = 1.496e11
e_Ellipse = 0.0167
G = 6.67430e-11

m_Sonne = 1.989e30
radius_Sonne = 6.9634e8
m_Erde = 5.972e24
radius_Erde = 6.371e6

m_Asteroid1 = 1.0e10
radius_Asteroid1 = 70
r_Asteroid1 = [-1.5e11, 8.0e10]
v_Asteroid1 = [14812.0, 22581.7]

# Der zweite Meteoroid ist im Modell derzeit optional.
m_Asteroid2 = 1.0e10
radius_Asteroid2 = 100
r_Asteroid2 = [1.5711168e11, 0.0]
v_Asteroid2 = [-5000.0, 30195.6]

T = 365.25 * 24 * 60 * 60
N = int(365.25 * 24 * 2)
dt = T / N  # 3600 s pro Schritt

# Demonstrationswerte, KEINE realistischen Missions- oder Waffenleistungen.
# Bei alten Werten (< 1e11 N·s) war Delta-v gerade bei schweren Asteroiden
# kaum sichtbar. Die neuen Abstufungen zeigen den Masse-Effekt deutlicher.
# Wiedergabefaktoren der Qt-Animation (nur Anzeige, dt bleibt konstant).
PLAYBACK_SPEEDS = (0.5, 1.0, 1.5, 2.0, 4.0)

ABWEHR_METHODEN = {
    "Satellitenstoß": 1.0e10,
    "Rakete": 1.0e12,
    "Explosion": 1.0e14,
}


# =============================================================================
# Asteroiden-Katalog: 10 leichte, 10 schwere und ein extremes Beispiel
# =============================================================================
# Startwerte für Kollisionsbahnen im verwendeten RK4-Modell.
# Jeder Fall wurde einzeln ohne Abwehr mit 3600 s und 1800 s
# Grundschrittweite sowie kleineren Schritten in Erdnähe geprüft.
# Positionen in m, Geschwindigkeiten in m/s, Massen in kg.
# target_impact_day gibt den ungefähren Einschlagstag an.
# Das planetengroße Extrembeispiel zeigt im vereinfachten
# Verschmelzungsmodell eine deutlich veränderte Erdbahn.

ASTEROIDEN_KATALOG = [
    {
        "id": "leicht_01",
        "name": "Leicht 01 – Weiter Bogen",
        "category": "Leicht",
        "mass_kg": 196349540.84936205,
        "diameter_m": 50,
        "position_m": [1161216021.219761, 133850282758.95114],
        "velocity_m_s": [-18894.46694535911, 21527.27971576827],
        "target_impact_day": 150,
    },
    {
        "id": "leicht_02",
        "name": "Leicht 02 – Enge Sonnenrunde",
        "category": "Leicht",
        "mass_kg": 538783140.0906495,
        "diameter_m": 70,
        "position_m": [-95701081269.15495, -24403235701.87537],
        "velocity_m_s": [-22065.093139473476, -28718.56515985002],
        "target_impact_day": 220,
    },
    {
        "id": "leicht_03",
        "name": "Leicht 03 – Gegenläufer",
        "category": "Leicht",
        "mass_kg": 1145110522.2334795,
        "diameter_m": 90,
        "position_m": [-26673016896.17628, -131313534332.25522],
        "velocity_m_s": [-25756.868593536856, 17270.155136487516],
        "target_impact_day": 280,
    },
    {
        "id": "leicht_04",
        "name": "Leicht 04 – Weite Ellipse",
        "category": "Leicht",
        "mass_kg": 2090729910.9640071,
        "diameter_m": 110,
        "position_m": [-135110074366.80081, -159126159805.712],
        "velocity_m_s": [15036.188160794563, -6531.584152173796],
        "target_impact_day": 180,
    },
    {
        "id": "leicht_05",
        "name": "Leicht 05 – Sonnennaher Anflug",
        "category": "Leicht",
        "mass_kg": 3451039529.9683876,
        "diameter_m": 130,
        "position_m": [78815169506.89604, -203573135517.9248],
        "velocity_m_s": [4612.855826893485, 6026.79608661024],
        "target_impact_day": 310,
    },
    {
        "id": "leicht_06",
        "name": "Leicht 06 – Außenbogen",
        "category": "Leicht",
        "mass_kg": 5301437602.9327755,
        "diameter_m": 150,
        "position_m": [217582256254.7841, 46671962503.94125],
        "velocity_m_s": [-7035.864254338713, 19902.265255621463],
        "target_impact_day": 250,
    },
    {
        "id": "leicht_07",
        "name": "Leicht 07 – Doppelrunde",
        "category": "Leicht",
        "mass_kg": 7717322353.543326,
        "diameter_m": 170,
        "position_m": [94743031473.53174, -9255212757.942078],
        "velocity_m_s": [-22971.07091920577, 29232.115412303603],
        "target_impact_day": 330,
    },
    {
        "id": "leicht_08",
        "name": "Leicht 08 – Gegenläufige Ellipse",
        "category": "Leicht",
        "mass_kg": 10774092005.486195,
        "diameter_m": 190,
        "position_m": [-202440229658.37985, 40611922385.01189],
        "velocity_m_s": [455.2082651575361, 13924.215454067591],
        "target_impact_day": 200,
    },
    {
        "id": "leicht_09",
        "name": "Leicht 09 – Lange Rückkehr",
        "category": "Leicht",
        "mass_kg": 16725839287.712057,
        "diameter_m": 220,
        "position_m": [95183917293.9946, -77078352580.28955],
        "velocity_m_s": [10405.588198976311, 33177.55040268813],
        "target_impact_day": 300,
    },
    {
        "id": "leicht_10",
        "name": "Leicht 10 – Zwei Sonnenrunden",
        "category": "Leicht",
        "mass_kg": 24543692606.170258,
        "diameter_m": 250,
        "position_m": [159009182347.87015, -2215026713.146063],
        "velocity_m_s": [1453.8303180031082, 16927.85230462318],
        "target_impact_day": 350,
    },
    {
        "id": "schwer_01",
        "name": "Schwer 01 – Weiter Rückkehrbogen",
        "category": "Schwer",
        "mass_kg": 196349540849.36206,
        "diameter_m": 500,
        "position_m": [32986194436.70608, 107083364602.38391],
        "velocity_m_s": [-19285.587968026957, 29476.859877256262],
        "target_impact_day": 160,
    },
    {
        "id": "schwer_02",
        "name": "Schwer 02 – Enge Sonnenkurve",
        "category": "Schwer",
        "mass_kg": 538783140090.6495,
        "diameter_m": 700,
        "position_m": [-28143986522.475082, 3799383803.6196804],
        "velocity_m_s": [-77775.18109858154, -43705.13582612687],
        "target_impact_day": 230,
    },
    {
        "id": "schwer_03",
        "name": "Schwer 03 – Schneller Gegenläufer",
        "category": "Schwer",
        "mass_kg": 1570796326794.8965,
        "diameter_m": 1000,
        "position_m": [-109342681297.08382, -9510693700.119444],
        "velocity_m_s": [-2458.513027859529, 38990.85680898817],
        "target_impact_day": 290,
    },
    {
        "id": "schwer_04",
        "name": "Schwer 04 – Weite Rückkehr",
        "category": "Schwer",
        "mass_kg": 5301437602932.775,
        "diameter_m": 1500,
        "position_m": [-162647120990.78387, -152001648150.91727],
        "velocity_m_s": [9538.764349140238, -8392.482059037184],
        "target_impact_day": 190,
    },
    {
        "id": "schwer_05",
        "name": "Schwer 05 – Sonnenrunde",
        "category": "Schwer",
        "mass_kg": 12566370614359.172,
        "diameter_m": 2000,
        "position_m": [69485793498.4437, -195157950395.2939],
        "velocity_m_s": [10401.4955614312, 6303.9712510243535],
        "target_impact_day": 320,
    },
    {
        "id": "schwer_06",
        "name": "Schwer 06 – Großer Außenbogen",
        "category": "Schwer",
        "mass_kg": 42411500823462.2,
        "diameter_m": 3000,
        "position_m": [229574935617.52576, 81794643477.47272],
        "velocity_m_s": [-9365.828926095, 17035.559411716058],
        "target_impact_day": 260,
    },
    {
        "id": "schwer_07",
        "name": "Schwer 07 – Doppelrunde",
        "category": "Schwer",
        "mass_kg": 100530964914873.38,
        "diameter_m": 4000,
        "position_m": [131675398236.53694, -60975063389.3807],
        "velocity_m_s": [-7355.258915050388, 17426.305989036322],
        "target_impact_day": 340,
    },
    {
        "id": "schwer_08",
        "name": "Schwer 08 – Gegenläufiger Bogen",
        "category": "Schwer",
        "mass_kg": 196349540849362.06,
        "diameter_m": 5000,
        "position_m": [-185090510232.86047, 96122685283.45874],
        "velocity_m_s": [9617.545332896865, 14471.438153121457],
        "target_impact_day": 210,
    },
    {
        "id": "schwer_09",
        "name": "Schwer 09 – Lange Ellipse",
        "category": "Schwer",
        "mass_kg": 538783140090649.5,
        "diameter_m": 7000,
        "position_m": [10021868852.757854, -167243063887.60617],
        "velocity_m_s": [21809.787960546277, 4761.948222683749],
        "target_impact_day": 305,
    },
    {
        "id": "schwer_10",
        "name": "Schwer 10 – Zwei Sonnenbögen",
        "category": "Schwer",
        "mass_kg": 1570796326794896.5,
        "diameter_m": 10000,
        "position_m": [95328708428.93152, 92866919775.91525],
        "velocity_m_s": [-25109.748207377066, 10017.388997635911],
        "target_impact_day": 355,
    },
    {
        "id": "schwer_extrem",
        "name": "Extrem – Planeten-Einschlag",
        "category": "Schwer",
        "mass_kg": 1e24,
        "diameter_m": 8000000.0,
        "position_m": [-125081702717.94376, -105631170482.61623],
        "velocity_m_s": [-9759.483985699359, 9384.806558884991],
        "target_impact_day": 210,
    },
]

# Automatische Nahansicht (nur Anzeige, unabhängig von ADAPTIVE_STEPS).
CLOSEUP_DISTANCE = 3.0e8  # m, Abstand der Mittelpunkte (300 000 km)
CLOSEUP_MAX_FRAME_STEP = 0.20  # maximal 12 simulierte Minuten je Bild
CLOSEUP_DISTANCE_FRACTION = 0.06  # maximaler relativer Weg je Nahbild
ANIMATION_INTERVAL_MS = 45

# Physik unabhängig vom Close-up. Grenzen: Mittelpunktabstand in Metern.
ADAPTIVE_STEPS = ((1.0e7, 1.0), (5.0e7, 10.0), (3.0e8, 60.0))
IMPACT_AFTERGLOW_SECONDS = 180.0  # schematische Markierung nach dem Aufschlag
