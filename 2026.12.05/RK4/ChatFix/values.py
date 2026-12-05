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
        "name": "Leicht 01",
        "category": "Leicht",
        "mass_kg": 196349540.84936205,
        "diameter_m": 50,
        "position_m": [167572244089.62402, 20852333343.397167],
        "velocity_m_s": [-12807.284492105666, 18469.395516088185],
        "target_impact_day": 20,
    },
    {
        "id": "leicht_02",
        "name": "Leicht 02",
        "category": "Leicht",
        "mass_kg": 538783140.0906495,
        "diameter_m": 70,
        "position_m": [145663019775.91772, 41550254649.84342],
        "velocity_m_s": [-298.977281148499, 15491.753477558948],
        "target_impact_day": 30,
    },
    {
        "id": "leicht_03",
        "name": "Leicht 03",
        "category": "Leicht",
        "mass_kg": 1145110522.2334795,
        "diameter_m": 90,
        "position_m": [99872315763.40202, 29775559845.441574],
        "velocity_m_s": [17209.65496178326, 25624.920031706748],
        "target_impact_day": 40,
    },
    {
        "id": "leicht_04",
        "name": "Leicht 04",
        "category": "Leicht",
        "mass_kg": 2090729910.9640071,
        "diameter_m": 110,
        "position_m": [46756067270.81368, -23200843325.345577],
        "velocity_m_s": [51355.77397279615, 34179.03190596684],
        "target_impact_day": 50,
    },
    {
        "id": "leicht_05",
        "name": "Leicht 05",
        "category": "Leicht",
        "mass_kg": 3451039529.9683876,
        "diameter_m": 130,
        "position_m": [50526885351.64981, -71106718723.05565],
        "velocity_m_s": [36776.28983123014, 31497.746423767847],
        "target_impact_day": 60,
    },
    {
        "id": "leicht_06",
        "name": "Leicht 06",
        "category": "Leicht",
        "mass_kg": 5301437602.9327755,
        "diameter_m": 150,
        "position_m": [135159838988.46223, -96231687400.12698],
        "velocity_m_s": [4755.40985750681, 37650.26696037624],
        "target_impact_day": 75,
    },
    {
        "id": "leicht_07",
        "name": "Leicht 07",
        "category": "Leicht",
        "mass_kg": 7717322353.543326,
        "diameter_m": 170,
        "position_m": [254069349516.06967, -37538696507.83743],
        "velocity_m_s": [-20835.00111461448, 28926.39133541221],
        "target_impact_day": 90,
    },
    {
        "id": "leicht_08",
        "name": "Leicht 08",
        "category": "Leicht",
        "mass_kg": 10774092005.486195,
        "diameter_m": 190,
        "position_m": [317657797606.0193, 104697496207.34744],
        "velocity_m_s": [-32219.754436432013, 11247.86931854765],
        "target_impact_day": 105,
    },
    {
        "id": "leicht_09",
        "name": "Leicht 09",
        "category": "Leicht",
        "mass_kg": 16725839287.712057,
        "diameter_m": 220,
        "position_m": [272307745815.00607, 260124600459.6484],
        "velocity_m_s": [-29780.002225106127, -4386.043327080875],
        "target_impact_day": 120,
    },
    {
        "id": "leicht_10",
        "name": "Leicht 10",
        "category": "Leicht",
        "mass_kg": 24543692606.170258,
        "diameter_m": 250,
        "position_m": [113540587135.98091, 400717280839.77966],
        "velocity_m_s": [-19524.190742901203, -15757.491818301836],
        "target_impact_day": 150,
    },
    {
        "id": "schwer_01",
        "name": "Schwer 01",
        "category": "Schwer",
        "mass_kg": 196349540849.36206,
        "diameter_m": 500,
        "position_m": [160777093049.27792, 33198787642.499172],
        "velocity_m_s": [-7456.123432850698, 15518.844247758903],
        "target_impact_day": 25,
    },
    {
        "id": "schwer_02",
        "name": "Schwer 02",
        "category": "Schwer",
        "mass_kg": 538783140090.6495,
        "diameter_m": 700,
        "position_m": [125057142357.19635, 41624061314.98271],
        "velocity_m_s": [7548.394878851775, 18800.466265079514],
        "target_impact_day": 35,
    },
    {
        "id": "schwer_03",
        "name": "Schwer 03",
        "category": "Schwer",
        "mass_kg": 1570796326794.8965,
        "diameter_m": 1000,
        "position_m": [73823788184.97934, 6773225402.913598],
        "velocity_m_s": [30705.94148155084, 33932.63628954684],
        "target_impact_day": 45,
    },
    {
        "id": "schwer_04",
        "name": "Schwer 04",
        "category": "Schwer",
        "mass_kg": 5301437602932.775,
        "diameter_m": 1500,
        "position_m": [33479048120.466908, -47727777608.5403],
        "velocity_m_s": [53352.31971499964, 26254.883848177404],
        "target_impact_day": 55,
    },
    {
        "id": "schwer_05",
        "name": "Schwer 05",
        "category": "Schwer",
        "mass_kg": 12566370614359.172,
        "diameter_m": 2000,
        "position_m": [88889637236.56622, -87239481323.13004],
        "velocity_m_s": [19298.04338299813, 37032.52698419051],
        "target_impact_day": 65,
    },
    {
        "id": "schwer_06",
        "name": "Schwer 06",
        "category": "Schwer",
        "mass_kg": 42411500823462.2,
        "diameter_m": 3000,
        "position_m": [196091878049.23874, -77147811920.93065],
        "velocity_m_s": [-9856.446064351689, 35400.38085172702],
        "target_impact_day": 80,
    },
    {
        "id": "schwer_07",
        "name": "Schwer 07",
        "category": "Schwer",
        "mass_kg": 100530964914873.38,
        "diameter_m": 4000,
        "position_m": [294788079001.70825, 23423857073.475662],
        "velocity_m_s": [-28371.1543017112, 21051.6484873276],
        "target_impact_day": 95,
    },
    {
        "id": "schwer_08",
        "name": "Schwer 08",
        "category": "Schwer",
        "mass_kg": 196349540849362.06,
        "diameter_m": 5000,
        "position_m": [307796665559.99115, 179078047418.0775],
        "velocity_m_s": [-32361.638239639728, 3321.639220099987],
        "target_impact_day": 110,
    },
    {
        "id": "schwer_09",
        "name": "Schwer 09",
        "category": "Schwer",
        "mass_kg": 538783140090649.5,
        "diameter_m": 7000,
        "position_m": [212665259826.3587, 322326967802.5466],
        "velocity_m_s": [-25486.11152548769, -9541.060480395243],
        "target_impact_day": 130,
    },
    {
        "id": "schwer_10",
        "name": "Schwer 10",
        "category": "Schwer",
        "mass_kg": 1570796326794896.5,
        "diameter_m": 10000,
        "position_m": [24734368517.815674, 401413406904.9479],
        "velocity_m_s": [-14755.721787837298, -15570.752326782233],
        "target_impact_day": 160,
    },
    {
        "id": "schwer_extrem",
        "name": "Extrem – Planetenkoerper",
        "category": "Schwer",
        "mass_kg": 1e24,
        "diameter_m": 8000000.0,
        "position_m": [147507767936.6472, 29950182317.303722],
        "velocity_m_s": [-583.019306347669, 13605.53393494109],
        "target_impact_day": 20,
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
