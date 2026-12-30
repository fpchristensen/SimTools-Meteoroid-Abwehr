"""Physikalisches Modell, Datenklassen und Hilfsfunktionen der Simulation.

Enthält das Gravitationsmodell, Impulsänderungen und zwei Integratoren:
``simulate_system`` (Euler-Cromer mit festen Zeitschritten) sowie
``simulate_trajectory`` (Runge-Kutta 4 mit adaptiven Unterzeitschritten).
Die GUI verwendet die adaptive RK4-Simulation. Das Modul benötigt weder
PyQt6 noch Matplotlib.
"""

from dataclasses import dataclass, field

import numpy as np
from values import (
    G, ASTEROIDEN_KATALOG,
    a_Ellipse, e_Ellipse, m_Sonne, radius_Sonne, m_Erde, radius_Erde,
    m_Asteroid1, radius_Asteroid1, r_Asteroid1, v_Asteroid1,
)


class CelestialBody:
    """Repräsentiert einen Himmelskörper im zweidimensionalen Gravitationsmodell.

    Attributes:
        name (str): Eindeutiger Name des Körpers.
        mass (float): Masse in kg.
        radius (float): Radius in m.
        r (np.ndarray): Positionsvektor mit zwei Koordinaten in m.
        v (np.ndarray): Geschwindigkeitsvektor mit zwei Komponenten in m/s.
    """

    def __init__(self, name, mass, radius, r, v):
        """Initialisiert einen Himmelskörper und konvertiert seine Vektoren in Arrays.

        Args:
            name (str): Eindeutiger Körpername.
            mass (float): Masse in kg.
            radius (float): Radius in m.
            r (Sequence[float]): Startposition ``[x, y]`` in m.
            v (Sequence[float]): Anfangsgeschwindigkeit ``[vx, vy]`` in m/s.
        """
        self.name = name
        self.mass = mass
        self.radius = radius
        self.r = np.array(r, dtype=float)
        self.v = np.array(v, dtype=float)


def orbital_data(axis, eccentricity, central_mass):
    """Berechnet Position und Geschwindigkeit im Perihel einer Keplerellipse.

    Args:
        axis (float): Große Halbachse in m.
        eccentricity (float): Numerische Exzentrizität.
        central_mass (float): Masse des Zentralkörpers in kg.

    Returns:
        tuple[np.ndarray, np.ndarray]: Zweidimensionale Position in m und
            Geschwindigkeit in m/s am Perihel.
    """
    r = np.array([axis * (1 - eccentricity), 0.0], dtype=float)
    v = np.array([
        0.0,
        np.sqrt(G * central_mass * (1 + eccentricity)
                / (axis * (1 - eccentricity))),
    ], dtype=float)
    return r, v


def acceleration(body, other_bodies):
    """Berechnet die resultierende Gravitationsbeschleunigung eines Körpers.

    Args:
        body (CelestialBody): Körper, für den die Beschleunigung gesucht ist.
        other_bodies (list[CelestialBody]): Alle beteiligten Körper, auch ``body``.

    Returns:
        np.ndarray: Beschleunigungsvektor ``[ax, ay]`` in m/s².

    Raises:
        ValueError: Wenn zwei verschiedene Körper dieselbe Position haben.
    """
    a = np.array([0.0, 0.0])
    for other_body in other_bodies:
        if other_body is body:
            continue
        direction = other_body.r - body.r
        distance = np.linalg.norm(direction)
        if distance == 0:
            raise ValueError("Zwei Körper befinden sich am selben Ort.")
        a += G * other_body.mass * direction / distance**3
    return a


def check_collision(bodies):
    """Prüft, ob sich die Oberflächen zweier Körper berühren oder überlappen.

    Args:
        bodies (list[CelestialBody]): Zu prüfende Himmelskörper.

    Returns:
        tuple[str, str] | None: Namen des ersten gefundenen Kontaktpaars;
            ``None``, wenn kein Kontakt vorliegt.
    """
    for i, body in enumerate(bodies):
        for other_body in bodies[i + 1:]:
            distance = np.linalg.norm(other_body.r - body.r)
            if distance <= body.radius + other_body.radius:
                return body.name, other_body.name
    return None


def deflect_asteroid(asteroid, impulse, angle):
    """Ändert die Geschwindigkeit eines Körpers durch einen einmaligen Impuls.

    Verwendet ``Δv = J / m`` und den Winkel im mathematischen Koordinatensystem:
    0° zeigt nach rechts, 90° nach oben. Der Körper wird direkt verändert.

    Args:
        asteroid (CelestialBody): Körper, auf den der Impuls wirkt.
        impulse (float): Impulsbetrag in N·s.
        angle (float): Richtung in Grad ab der positiven x-Achse gegen den Uhrzeigersinn.

    Raises:
        ValueError: Bei negativem Impuls oder nicht positiver Körpermasse.
    """
    if impulse < 0:
        raise ValueError("Der Impulsbetrag darf nicht negativ sein.")
    if asteroid.mass <= 0:
        raise ValueError("Die Masse des Asteroiden muss positiv sein.")

    angle_rad = np.radians(angle)
    impulse_vector = impulse * np.array([
        np.cos(angle_rad), np.sin(angle_rad)
    ])
    asteroid.v += impulse_vector / asteroid.mass


def simulate_system(bodies, N, dt,
                    asteroid=None, impulse=0, time=0, angle=0,
                    defense_actions=None):
    """Simuliert die Körperbahnen mit dem Euler-Cromer-Verfahren und festen Schritten.

    Diese ältere Schnittstelle unterstützt einen einzelnen Impuls sowie eine Liste
    weiterer Impulse. Die Qt-Oberfläche verwendet stattdessen
    ``simulate_trajectory`` mit adaptivem Runge-Kutta-4-Verfahren.

    Args:
        bodies (list[CelestialBody]): Körper mit Anfangswerten; werden verändert.
        N (int): Höchstzahl der Zeitschritte.
        dt (float): Schrittweite in s.
        asteroid (CelestialBody | None): Optionaler Zielkörper eines Einzelimpulses.
        impulse (float): Betrag des Einzelimpulses in N·s.
        time (float): Zeitpunkt des Einzelimpulses in s; auf den nächsten
            ganzzahligen Simulationsschritt aufgerundet.
        angle (float): Richtung des Einzelimpulses in Grad ab der positiven x-Achse.
        defense_actions (list[dict] | None): Zusätzliche Aktionen mit den Schlüsseln
            ``frame``, ``target``, ``impulse`` und ``angle``.

    Returns:
        tuple[np.ndarray, np.ndarray, tuple[str, str] | None]: Positionen und
            Geschwindigkeiten als Arrays der Form ``(Zeitpunkte, Körper, 2)`` sowie
            das erste kollidierende Namenspaar oder ``None``.

    Notes:
        Euler-Cromer aktualisiert erst die Geschwindigkeit und damit anschließend
        die Position. Aktionen bei Frame 0 wirken auf den Anfangszustand;
        Impulse an späteren Frames wirken nach dem jeweils abgeschlossenen Schritt.
        Bei einer Kollision endet die Berechnung nach dem betreffenden Schritt.

    Raises:
        ValueError: Bei ungültigen Zeiten, Aktionen, Körpernamen oder bereits
            überlappenden Startpositionen.
    """
    if dt <= 0 or N < 0:
        raise ValueError("dt muss positiv und N darf nicht negativ sein.")
    if time < 0:
        raise ValueError("Der Ablenkungszeitpunkt darf nicht negativ sein.")
    if asteroid is not None and asteroid not in bodies:
        raise ValueError("Der abgelenkte Asteroid muss in bodies stehen.")

    # Eine Aktion erhält ihre eigene Referenz auf den tatsächlich simulierten
    # Körper, damit verschiedene Asteroiden im selben Lauf abgelenkt werden.
    names = {body.name: body for body in bodies}
    if len(names) != len(bodies):
        raise ValueError("Alle Körper benötigen eindeutige Namen.")
    actions_by_frame = {}
    entries = list(defense_actions or [])
    if asteroid is not None:
        entries.append({
            "frame": int(np.ceil(time / dt)),
            "target": asteroid.name,
            "impulse": impulse,
            "angle": angle,
        })

    for entry in entries:
        frame = entry["frame"]
        if isinstance(frame, (bool, np.bool_)) or int(frame) != frame:
            raise ValueError("Ein Impuls-Frame muss eine ganze Zahl sein.")
        frame = int(frame)
        if not 0 <= frame <= N:
            raise ValueError(f"Impuls-Frame {frame} liegt außerhalb der Simulation.")
        target = entry["target"]
        if target not in names:
            raise ValueError(f"Unbekannter Impuls-Zielkörper: {target}")
        value = float(entry["impulse"])
        direction = float(entry["angle"])
        if not np.isfinite(value) or value < 0 or not np.isfinite(direction):
            raise ValueError("Impulsbetrag/-richtung muss endlich und gültig sein.")
        actions_by_frame.setdefault(frame, []).append(
            (names[target], value, direction)
        )

    collision = check_collision(bodies)
    if collision is not None:
        raise ValueError(
            f"Ungültige Startposition: {collision[0]} und {collision[1]} "
            "berühren sich bereits. Bitte Startwerte ändern."
        )

    for target, value, direction in actions_by_frame.get(0, []):
        deflect_asteroid(target, value, direction)

    r_list = [[body.r.copy() for body in bodies]]
    v_list = [[body.v.copy() for body in bodies]]

    for n in range(N):
        accelerations = [acceleration(body, bodies) for body in bodies]
        for i, body in enumerate(bodies):
            body.v += accelerations[i] * dt
            body.r += body.v * dt

        collision = check_collision(bodies)
        if collision is None:
            for target, value, direction in actions_by_frame.get(n + 1, []):
                deflect_asteroid(target, value, direction)

        r_list.append([body.r.copy() for body in bodies])
        v_list.append([body.v.copy() for body in bodies])

        if collision is not None:
            break

    return np.array(r_list), np.array(v_list), collision


def start_defense(frame, angle, impulse, asteroid_name,
                  create_bodies, N, dt):
    """Berechnet einen neuen Euler-Cromer-Lauf mit einem einzelnen Abwehrimpuls.

    Args:
        frame (int): Zeitschritt, an dem der Impuls wirksam werden soll.
        angle (float): Richtung des Impulses in Grad ab der positiven x-Achse.
        impulse (float): Impulsbetrag in N·s.
        asteroid_name (str): Name des abzuwehrenden Körpers.
        create_bodies (Callable[[], list[CelestialBody]]): Fabrikfunktion für
            unabhängige Körper mit denselben Anfangswerten.
        N (int): Maximale Anzahl an Zeitschritten.
        dt (float): Schrittweite in s.

    Returns:
        tuple[np.ndarray, tuple[str, str] | None]: Positionsverlauf und erstes
            kollidierendes Körperpaar oder ``None``.

    Raises:
        ValueError: Wenn der Zielkörper nicht existiert oder die Simulation
            ungültige Eingaben erhält.
    """
    new_bodies = create_bodies()
    asteroid = next(
        (body for body in new_bodies if body.name == asteroid_name), None
    )
    if asteroid is None:
        raise ValueError(f"Unbekannter Asteroid: {asteroid_name}")

    time = frame * dt
    new_r_values, _, new_collision = simulate_system(
        new_bodies, N, dt,
        asteroid=asteroid,
        impulse=impulse,
        time=time,
        angle=angle,
    )
    return new_r_values, new_collision


@dataclass
class AsteroidSettings:
    """Speichert die in der Oberfläche konfigurierbaren Anfangswerte eines Asteroiden.

    Attributes:
        name (str): Frei vergebener Name.
        scenario (str): Szenario, etwa ``"Kollision"`` oder ``"Vorbeiflug"``.
        profile (str): Gewichtsklasse oder ``"Eigener Asteroid"``.
        catalog_id (str | None): ID eines Katalogeintrags oder ``None``.
        diameter_m (float): Durchmesser in m.
        mass_kg (float): Masse in kg.
        position (np.ndarray): Zweidimensionale Anfangsposition in m.
        velocity (np.ndarray): Zweidimensionale Anfangsgeschwindigkeit in m/s.
    """
    name: str
    scenario: str = "Kollision"
    profile: str = "Klein und Leicht"
    catalog_id: str | None = None
    diameter_m: float = 2 * radius_Asteroid1
    mass_kg: float = m_Asteroid1
    position: np.ndarray = field(
        default_factory=lambda: np.array(r_Asteroid1, dtype=float)
    )
    velocity: np.ndarray = field(
        default_factory=lambda: np.array(v_Asteroid1, dtype=float)
    )


# Der Katalog kommt ausschließlich aus values.py. Für den schnellen Zugriff
# wird einmal ein Index aus den dort definierten Einträgen erzeugt.
_KATALOG_INDEX = {entry["id"]: entry for entry in ASTEROIDEN_KATALOG}


def profiles(category):
    """Filtert die Beispielbahnen nach Gewichtsklasse.

    Args:
        category (str): Katalogkategorie ``"Leicht"`` oder ``"Schwer"``.

    Returns:
        list[dict]: Katalogeinträge der gewählten Kategorie; bei unbekannter
            Kategorie eine leere Liste.
    """
    return [entry for entry in ASTEROIDEN_KATALOG if entry["category"] == category]


def entry_for(profile_id):
    """Sucht einen Katalogeintrag anhand seiner eindeutigen Profil-ID.

    Args:
        profile_id (str): ID, beispielsweise ``"leicht_03"``.

    Returns:
        dict: Originaleintrag aus dem Katalog.

    Raises:
        KeyError: Wenn die ID unbekannt ist.
    """
    return _KATALOG_INDEX[profile_id]


def catalog_settings(profile_id, name):
    """Erstellt unabhängig bearbeitbare Anfangswerte aus einem Katalogprofil.

    Args:
        profile_id (str): ID der gewählten Beispielbahn.
        name (str): Anzeigename des neuen Asteroiden.

    Returns:
        AsteroidSettings: Konfiguration mit kopierten Positions- und
            Geschwindigkeitsvektoren.

    Raises:
        KeyError: Wenn die Profil-ID nicht existiert.
    """
    entry = entry_for(profile_id)
    return AsteroidSettings(
        name=name,
        scenario="Kollision",
        profile=("Klein und Leicht" if entry["category"] == "Leicht"
                 else "Groß und Schwer"),
        catalog_id=profile_id,
        diameter_m=entry["diameter_m"],
        mass_kg=entry["mass_kg"],
        position=np.array(entry["position_m"], dtype=float),
        velocity=np.array(entry["velocity_m_s"], dtype=float),
    )


def classify_baseline_scenarios(asteroids, trajectory, stop_on_impact, max_frame):
    """Ordnet jedem Asteroiden das berechnete Szenario ohne Abwehr zu.

    ``"Kollision"`` bedeutet Kontakt mit der Erde. Andere Kontakte (etwa
    mit der Sonne) werden separat ausgewiesen. Endet der Referenzlauf wegen
    eines früheren Kontakts, bleiben die übrigen Verläufe unbestimmt; nur
    ein vollständig gerechneter Verlauf ohne Erdkontakt gilt als Vorbeiflug.

    Args:
        asteroids (list[AsteroidSettings]): Aktuell konfigurierte Asteroiden.
        trajectory (Trajectory | None): Referenzbahn ohne Abwehraktionen.
        stop_on_impact (bool): Ob der Referenzlauf beim ersten Kontakt stoppt.
        max_frame (int): Planmäßiger letzter Frameindex der Simulation.

    Returns:
        dict[str, str]: Status ``"Kollision"``, ``"Vorbeiflug"``,
            ``"Andere Kollision"`` oder ``"Nicht bestimmbar"`` je Name.
    """
    result = {}
    if trajectory is None or len(trajectory.frames) == 0:
        return {a.name: "Nicht bestimmbar" for a in asteroids}

    names = ["Sonne", "Erde", *(a.name for a in asteroids)]
    earth_hits = set()
    other_hits = set()
    for impact in trajectory.impacts:
        first, second = (names[i] for i in impact.pair)
        if "Erde" in (first, second):
            earth_hits.update(name for name in (first, second) if name != "Erde")
        else:
            other_hits.update((first, second))

    ended_early = (
        stop_on_impact and trajectory.frames[-1] < max_frame - 1e-8
    )
    for asteroid in asteroids:
        if asteroid.name in earth_hits:
            result[asteroid.name] = "Kollision"
        elif asteroid.name in other_hits:
            result[asteroid.name] = "Andere Kollision"
        elif ended_early:
            result[asteroid.name] = "Nicht bestimmbar"
        else:
            result[asteroid.name] = "Vorbeiflug"
    return result


def create_bodies(asteroids):
    """Erzeugt für einen neuen Simulationslauf Sonne, Erde und die Asteroiden.

    Args:
        asteroids (list[AsteroidSettings]): Konfigurierte Asteroiden.

    Returns:
        list[CelestialBody]: Frische Körperobjekte in der Reihenfolge Sonne,
            Erde und anschließend die übergebenen Asteroiden.
    """
    sun = CelestialBody("Sonne", m_Sonne, radius_Sonne, [0, 0], [0, 0])
    earth_r, earth_v = orbital_data(a_Ellipse, e_Ellipse, m_Sonne)
    earth = CelestialBody("Erde", m_Erde, radius_Erde, earth_r, earth_v)
    bodies = [sun, earth]
    for asteroid in asteroids:
        bodies.append(CelestialBody(
            asteroid.name, asteroid.mass_kg, asteroid.diameter_m / 2,
            asteroid.position.copy(), asteroid.velocity.copy(),
        ))
    return bodies


def interpolate_positions(positions, frame):
    """Interpoliert linear zwischen zwei gespeicherten Positionszuständen.

    Diese Hilfsfunktion arbeitet mit dem gleichmäßig indizierten Verlauf des
    älteren Euler-Cromer-Modells, nicht mit den adaptiven RK4-Zeitstempeln.

    Args:
        positions (np.ndarray): Ortsverlauf der Form ``(Zeitpunkte, Körper, 2)``.
        frame (float): Gesuchter, auch gebrochener Frameindex; auf den gültigen
            Bereich begrenzt.

    Returns:
        np.ndarray: Positionen aller Körper der Form ``(Körper, 2)`` in m.
    """
    frame = float(np.clip(frame, 0, len(positions) - 1))
    lower = int(frame)
    upper = min(lower + 1, len(positions) - 1)
    fraction = frame - lower
    return (1 - fraction) * positions[lower] + fraction * positions[upper]


def segment_radius_interval(start, end, radius):
    """Bestimmt, wann ein gerades Verbindungssegment einen Kreis durchquert.

    Args:
        start (np.ndarray): Relativer Anfangspositionsvektor.
        end (np.ndarray): Relativer Endpositionsvektor.
        radius (float): Radius des Kreises in denselben Einheiten wie die Vektoren.

    Returns:
        tuple[float, float] | None: Eintritts- und Austrittsparameter im Bereich
            von 0 bis 1; ``None`` ohne Überschneidung.
    """
    delta = end - start
    length_squared = float(np.dot(delta, delta))
    if length_squared == 0:
        return (0.0, 1.0) if np.linalg.norm(start) <= radius else None
    projection = -float(np.dot(start, delta)) / length_squared
    nearest = start + projection * delta
    remaining = radius**2 - float(np.dot(nearest, nearest))
    if remaining < -radius**2 * 1e-12:
        return None
    span = np.sqrt(max(0.0, remaining) / length_squared)
    entry = max(0.0, projection - span)
    exit_ = min(1.0, projection + span)
    return (float(entry), float(exit_)) if entry <= exit_ else None


def earth_encounter_windows(positions, radius, end_frame=None):
    """Bestimmt zusammengefasste Zeitintervalle für Nahbegegnungen mit der Erde.

    Die Berechnung nutzt lineare Strecken zwischen gespeicherten Positionen und
    setzt die Körperreihenfolge Sonne, Erde, weitere Körper voraus.

    Args:
        positions (np.ndarray): Ortsverlauf der Form ``(Zeitpunkte, Körper, 2)``.
        radius (float): Maximaler Abstand vom Erdmittelpunkt in m.
        end_frame (float | None): Optionaler letzter darstellbarer Frameindex.

    Returns:
        list[tuple[float, float]]: Vereinigte Ein- und Austrittsframes.
    """
    last = len(positions) - 1 if end_frame is None else float(end_frame)
    intervals = []
    for index in range(2, positions.shape[1]):
        relative = positions[:, index] - positions[:, 1]
        if len(relative) == 1:
            if np.linalg.norm(relative[0]) <= radius:
                intervals.append((0.0, 0.0))
            continue
        starts, ends = relative[:-1], relative[1:]
        delta = ends - starts
        length_sq = np.sum(delta * delta, axis=1)
        projection = np.divide(-np.sum(starts * delta, axis=1), length_sq,
                               out=np.zeros_like(length_sq), where=length_sq > 0)
        closest = starts + np.clip(projection, 0, 1)[:, None] * delta
        candidates = np.flatnonzero(np.linalg.norm(closest, axis=1) <= radius * (1 + 1e-12))
        for step in candidates:
            interval = segment_radius_interval(starts[step], ends[step], radius)
            if interval is not None:
                entry, exit_ = step + interval[0], min(last, step + interval[1])
                if entry <= exit_:
                    intervals.append((entry, exit_))
    merged = []
    for entry, exit_ in sorted(intervals):
        if merged and entry <= merged[-1][1] + 1e-9:
            merged[-1] = (merged[-1][0], max(merged[-1][1], exit_))
        else:
            merged.append((entry, exit_))
    return merged


def collision_contact_frame(positions, bodies, collision):
    """Schätzt den ersten Oberflächenkontakt im letzten Euler-Cromer-Schritt.

    Für die Darstellung wird der Schnitt einer linear interpolierten Relativbahn
    mit dem gemeinsamen Kontaktradius verwendet.

    Args:
        positions (np.ndarray): Gespeicherter Positionsverlauf.
        bodies (list[CelestialBody]): Körper mit Namen und Radien.
        collision (tuple[str, str] | None): Vom Modell erkanntes Kontaktpaar.

    Returns:
        float: Geschätzter, ggf. gebrochener Kontaktframe; bei fehlender
            Kollision der letzte gespeicherte Frame.
    """
    last = len(positions) - 1
    if collision is None or last == 0:
        return float(last)
    names = {body.name: i for i, body in enumerate(bodies)}
    i, j = (names[name] for name in collision)
    relative = positions[-2:, j] - positions[-2:, i]
    interval = segment_radius_interval(relative[0], relative[1], bodies[i].radius + bodies[j].radius)
    return last - 1 + interval[0] if interval is not None else float(last)


def next_playback_frame(frame, normal_step, windows, positions, earth_radius,
                        max_closeup_step, distance_fraction, end_frame):
    """Wählt im älteren Wiedergabemodell den nächsten sichtbaren Frame.

    Beim Eintritt in ein Nahbereichsintervall wird angehalten; innerhalb des
    Intervalls begrenzen maximale Schrittweite und relative Bewegung das Tempo.

    Args:
        frame (float): Derzeit angezeigter Frameindex.
        normal_step (float): Gewünschter Standardsprung in Frames.
        windows (list[tuple[float, float]]): Nahbereichsintervalle.
        positions (np.ndarray): Gleichmäßig gespeicherter Positionsverlauf.
        earth_radius (float): Erdradius in m.
        max_closeup_step (float): Höchster Sprung im Nahbereich in Frames.
        distance_fraction (float): Maximaler relativer Weg pro Bild als Anteil
            des Abstandes bzw. Erdradius.
        end_frame (float): Letzter anzeigbarer Frame.

    Returns:
        float: Nächster, maximal bis ``end_frame`` reichender Frameindex.
    """
    epsilon = 1e-9
    for entry, exit_ in windows:
        if frame < entry - epsilon:
            return min(frame + normal_step, entry, end_frame)
        if frame < exit_ - epsilon:
            lower = int(frame)
            upper = min(lower + 1, len(positions) - 1)
            current = interpolate_positions(positions, frame)
            distances = np.linalg.norm(current[2:] - current[1], axis=1)
            relative_step = ((positions[upper, 2:] - positions[upper, 1])
                             - (positions[lower, 2:] - positions[lower, 1]))
            speeds = np.linalg.norm(relative_step, axis=1)
            # Der zeitlich strengste Körper bestimmt den nächsten Bildschritt.
            allowed = np.divide(distance_fraction * np.maximum(distances, earth_radius),
                                speeds, out=np.full_like(speeds, np.inf), where=speeds > 0)
            step = min(max_closeup_step, float(np.min(allowed)))
            return min(frame + max(step, epsilon * 10), float(upper), exit_, end_frame)
    return min(frame + normal_step, end_frame)


@dataclass
class Impact:
    """Speichert ein berechnetes Kontakt- bzw. Verschmelzungsereignis.

    Attributes:
        frame (float): Kontaktzeit als ggf. gebrochener Frameindex.
        pair (tuple[int, int]): Indizes der kollidierenden Körper.
        survivor (int): Index des Körpers, der im Weiterlauf bestehen bleibt.
        absorbed (int): Index des aufgenommenen Körpers.
        contact (np.ndarray): Kontaktvektor relativ zum überlebenden Körper in m.
        energy (float): Im idealisierten vollständig unelastischen Stoß umgesetzte
            kinetische Energie in J.
        delta_v (np.ndarray): Geschwindigkeitsänderung des überlebenden Körpers in m/s.
        relative_speed (float): Relativgeschwindigkeit beim Kontakt in m/s.
    """
    frame: float
    pair: tuple[int, int]
    survivor: int
    absorbed: int
    contact: np.ndarray
    energy: float
    delta_v: np.ndarray
    relative_speed: float


@dataclass
class Trajectory:
    """Enthält zeitgestempelte Integrationszustände und Kollisionsereignisse.

    Attributes:
        frames (np.ndarray): Zeitpunkte als ggf. gebrochene Schrittindizes ``t/dt``.
        positions (np.ndarray): Positionen in m, Form ``(Zustände, Körper, 2)``.
        velocities (np.ndarray): Geschwindigkeiten in m/s, gleiche Form.
        impacts (list[Impact]): Erfasste Kontakt- und Stoßereignisse.

    Notes:
        Für nach einer Verschmelzung inaktive Körper stehen in späteren
        Positionen und Geschwindigkeiten ``NaN``-Werte.
    """
    frames: np.ndarray
    positions: np.ndarray
    velocities: np.ndarray
    impacts: list[Impact]

    def at(self, frame):
        """Interpoliert die Körperpositionen zu einem beliebigen Simulationsframe.

        Args:
            frame (float): Zeitpunkt als ggf. gebrochener Schrittindex.

        Returns:
            np.ndarray: Positionen aller Körper in m, Form ``(Körper, 2)``.
        """
        i = self.index(frame)
        if i == len(self.frames) - 1 or frame <= self.frames[i]:
            return self.positions[i].copy()
        f = (frame - self.frames[i]) / (self.frames[i + 1] - self.frames[i])
        return self.positions[i] + f * (self.positions[i + 1] - self.positions[i])

    def index(self, frame):
        """Sucht den letzten gespeicherten Zustand bis einschließlich eines Frames.

        Args:
            frame (float): Gesuchter Frameindex.

        Returns:
            int: Auf den gespeicherten Bereich begrenzter Arrayindex.
        """
        return int(np.clip(np.searchsorted(self.frames, frame, side='right') - 1,
                           0, len(self.frames) - 1))

    def absorbed_at(self, index, frame):
        """Prüft, ob ein Körper zum angefragten Zeitpunkt bereits aufgenommen wurde.

        Args:
            index (int): Index des Körpers.
            frame (float): Gesuchter Frameindex.

        Returns:
            bool: ``True`` erst für Zeitpunkte nach seinem Kontaktzeitpunkt.
        """
        return any(e.absorbed == index and frame > e.frame + 1e-10 for e in self.impacts)


def simulate_trajectory(bodies, N, dt, defense_actions=None, stop_on_impact=True, *, method="RK4"):
    """Integriert adaptiv mit RK4 oder für Vergleichsläufe mit Euler-Cromer.

    Die Grundzeitschritte werden bei einer Annäherung an die Erde verkleinert.
    Impulse werden an ganzzahligen Framegrenzen angewandt. Eine geometrische
    Kontaktprüfung innerhalb der Teilstrecken ermittelt den ersten Aufschlag.
    Bei ``stop_on_impact=False`` verschmelzen die Körper vollständig unelastisch;
    für den überlebenden Körper wird die Geschwindigkeit per Impulserhaltung
    angepasst, sein Radius jedoch unverändert gelassen.

    Args:
        bodies (list[CelestialBody]): Startkörper, deren Endwerte verändert werden.
        N (int): Anzahl der Grundzeitschritte.
        dt (float): Dauer eines Grundzeitschritts in s.
        defense_actions (list[dict] | None): Aktionen mit ``frame`` (ganzzahlig),
            ``target`` (Körpername), ``impulse`` (N·s) und ``angle`` (Grad ab
            positiver x-Achse gegen den Uhrzeigersinn).
        method (str): "RK4" (Standard) oder "Euler-Cromer" für den Vergleich.
        stop_on_impact (bool): ``True`` beendet die Rechnung beim ersten Kontakt;
            ``False`` führt sie nach idealisierten Verschmelzungen fort.

    Returns:
        Trajectory: Tatsächliche (auch ungleichmäßig beabstandete) Zeitpunkte,
            Positions- und Geschwindigkeitsarrays sowie Kontakt-Ereignisse.

    Raises:
        ValueError: Bei ungültiger Schrittweite, Zeitdauer, Aktion, doppelten
            Körpernamen oder schon anfangs berührenden Körpern.
    """
    from values import ADAPTIVE_STEPS
    if method not in ("RK4", "Euler-Cromer"):
        raise ValueError("Unbekanntes Integrationsverfahren.")
    if dt <= 0 or N < 0:
        raise ValueError('dt muss positiv und N darf nicht negativ sein.')
    names = {b.name: i for i, b in enumerate(bodies)}
    if len(names) != len(bodies):
        raise ValueError('Alle Körper benötigen eindeutige Namen.')
    initial = check_collision(bodies)
    if initial:
        raise ValueError(f'Ungültige Startposition: {initial[0]} und {initial[1]} berühren sich bereits.')
    actions = {}
    for a in defense_actions or []:
        k = a['frame']
        if int(k) != k or not 0 <= k <= N or a['target'] not in names:
            raise ValueError('Ungültiger Impulszeitpunkt oder Zielkörper.')
        if not np.isfinite(a['impulse']) or a['impulse'] < 0 or not np.isfinite(a['angle']):
            raise ValueError('Ungültiger Impulsbetrag oder Winkel.')
        actions.setdefault(int(k), []).append(a)
    r = np.array([b.r for b in bodies], dtype=float)
    v = np.array([b.v for b in bodies], dtype=float)
    mass = np.array([b.mass for b in bodies], dtype=float)
    rad = np.array([b.radius for b in bodies], dtype=float)
    active = np.ones(len(bodies), dtype=bool)
    frames, positions, velocities, impacts = [], [], [], []
    earth = names.get('Erde')
    sun = names.get('Sonne')
    t = 0.0

    def save(contact_index=None):
        """Speichert den aktuellen Integrationszustand unter seinem Zeitstempel.

        Args:
            contact_index (int | None): Optionaler, für das Kontaktbild noch
                sichtbarer Index eines ansonsten bereits aufgenommenen Körpers.
        """
        visible = active.copy()
        if contact_index is not None:
            visible[contact_index] = True
        rp, vp = r.copy(), v.copy()
        rp[~visible] = np.nan
        vp[~visible] = np.nan
        f = t / dt
        if frames and abs(f - frames[-1]) < 1e-12:
            frames[-1], positions[-1], velocities[-1] = f, rp, vp
        else:
            frames.append(f); positions.append(rp); velocities.append(vp)

    def apply_actions(k):
        """Wendet alle für einen Frame geplanten Impulse auf noch aktive Körper an.

        Args:
            k (int): Grundschrittindex, dessen Aktionen ausgeführt werden.
        """
        for a in actions.get(k, []):
            i = names[a['target']]
            if active[i]:
                a_rad = np.radians(a['angle'])
                v[i] += a['impulse'] / mass[i] * np.array([np.cos(a_rad), np.sin(a_rad)])

    def result():
        """Überträgt Endzustände auf die Körperobjekte und erstellt das Ergebnis.

        Returns:
            Trajectory: Gespeicherte Zeitpunkte, Zustände und Kontakt-Ereignisse.
        """
        for i, b in enumerate(bodies):
            b.r, b.v, b.mass = r[i].copy(), v[i].copy(), float(mass[i])
        return Trajectory(np.array(frames), np.array(positions), np.array(velocities), impacts)

    def integrationsschritt(r, v, h):
        """Berechnet einen Schritt des gewählten Verfahrens für alle aktiven Körper.

        Args:
            r (np.ndarray): Aktuelle Positionsvektoren in m.
            v (np.ndarray): Aktuelle Geschwindigkeitsvektoren in m/s.
            h (float): Integrationsschritt in s.

        Returns:
            tuple[np.ndarray, np.ndarray]: Aktualisierte Positionen und
                Geschwindigkeiten nach einem Integrationsschritt.
        """
        def a_berechnen(positionen):
            """Berechnet paarweise Gravitationsbeschleunigungen der aktiven Körper.

            Args:
                positionen (np.ndarray): Zweidimensionale Positionen aller Körper in m.

            Returns:
                np.ndarray: Beschleunigungen aller Körper in m/s²; inaktive Körper
                    erhalten Nullvektoren.
            """
            a = np.zeros_like(positionen)
            ids = np.flatnonzero(active)

            for i in ids:
                others = ids[ids != i]
                if len(others):
                    richtung = positionen[others] - positionen[i]
                    abstand = np.linalg.norm(richtung, axis=1)
                    a[i] = G * np.sum(
                        mass[others, None] * richtung / abstand[:, None]**3,
                        axis=0
                    )

            return a

        if method == "Euler-Cromer":
            v_neu = v + h * a_berechnen(r)
            return r + h * v_neu, v_neu

        k1_r = v
        k1_v = a_berechnen(r)

        k2_r = v + h / 2 * k1_v
        k2_v = a_berechnen(r + h / 2 * k1_r)

        k3_r = v + h / 2 * k2_v
        k3_v = a_berechnen(r + h / 2 * k2_r)

        k4_r = v + h * k3_v
        k4_v = a_berechnen(r + h * k3_r)

        r_neu = r + h / 6 * (k1_r + 2*k2_r + 2*k3_r + k4_r)
        v_neu = v + h / 6 * (k1_v + 2*k2_v + 2*k3_v + k4_v)

        return r_neu, v_neu
    apply_actions(0)
    save()
    for k in range(1, N + 1):
        boundary = k * dt
        while t < boundary - 1e-7:
            ids = np.flatnonzero(active)
            h = boundary - t

            # Identische Probeschritte nur einmal berechnen.
            probe_h = None
            # Schrittweite bei einer Annäherung an die Erde verkleinern
            if earth is not None and active[earth]:
                for i in ids:
                    if i == earth or i == sun:
                        continue

                    rel = r[i] - r[earth]

                    for limit, small_h in reversed(ADAPTIVE_STEPS):
                        if probe_h != h:
                            r_probe, v_probe = integrationsschritt(r, v, h)
                            probe_h = h
                        end = r_probe[i] - r_probe[earth]

                        if segment_radius_interval(rel, end, limit) is not None:
                            h = min(h, small_h)

            if probe_h == h:
                new_r, new_v = r_probe, v_probe
            else:
                new_r, new_v = integrationsschritt(r, v, h)
            hit = None
            for p, i in enumerate(ids):
                for j in ids[p + 1:]:
                    interval = segment_radius_interval(r[j] - r[i], new_r[j] - new_r[i], rad[i] + rad[j])
                    if interval is not None and (hit is None or interval[0] < hit[0]):
                        hit = (interval[0], int(i), int(j))
            if hit is None:
                r, v = new_r, new_v
                t += h
                if abs(t - boundary) < 1e-7:
                    t = boundary
                    apply_actions(k)
                save()
                continue
            fraction, i, j = hit
            r += fraction * (new_r - r)
            v += fraction * (new_v - v)
            t += h * fraction
            survivor, absorbed = (i, j) if mass[i] >= mass[j] else (j, i)
            relative = v[absorbed] - v[survivor]
            speed = float(np.linalg.norm(relative))
            factor = mass[absorbed] / (mass[survivor] + mass[absorbed])
            delta_v = factor * relative
            direction = r[absorbed] - r[survivor]
            contact = direction / max(np.linalg.norm(direction), 1e-30) * rad[survivor]
            impacts.append(Impact(t / dt, (i, j), survivor, absorbed, contact,
                                  0.5 * mass[survivor] * factor * speed**2, delta_v.copy(), speed))
            if stop_on_impact:
                save()
                return result()
            # Impulsübertragung ohne Subtraktion fast gleicher großer Zahlen.
            v[survivor] += delta_v
            mass[survivor] += mass[absorbed]
            active[absorbed] = False
            save(absorbed)
            # Rest des Schritts wird mit der neuen Masse erneut integriert.
            if abs(t - boundary) < 1e-7:
                t = boundary
                apply_actions(k)
                save(absorbed)
    return result()


def trajectory_windows(trajectory, radius, dt, afterglow=0.0):
    """Ermittelt Nahbereichsintervalle auf der adaptiven RK4-Zeitachse.

    Args:
        trajectory (Trajectory): Berechneter Verlauf mit Zeitstempeln und Kontakten.
        radius (float): Schwellabstand vom Erdmittelpunkt in m.
        dt (float): Dauer des Grundzeitschritts in s.
        afterglow (float): Zusätzliche Anzeigedauer nach Erdkontakt in s.

    Returns:
        list[tuple[float, float]]: Vereinte Intervalle in Frameeinheiten ``t/dt``.
    """
    frames = trajectory.frames
    intervals = []
    for i in range(2, trajectory.positions.shape[1]):
        relative = trajectory.positions[:, i] - trajectory.positions[:, 1]
        for k in range(len(frames) - 1):
            if not np.isfinite(relative[k:k+2]).all():
                continue
            # Schnelle Vorauswahl für weit entfernte Schritte.
            if min(np.linalg.norm(relative[k]), np.linalg.norm(relative[k+1])) > radius + np.linalg.norm(relative[k+1]-relative[k]):
                continue
            window = segment_radius_interval(relative[k], relative[k+1], radius)
            if window is not None:
                a, b = window
                width = frames[k+1] - frames[k]
                intervals.append((frames[k] + a*width, frames[k] + b*width))
    for event in trajectory.impacts:
        if 1 in event.pair and max(event.pair) >= 2:
            intervals.append((event.frame, min(frames[-1], event.frame + afterglow/dt)))
    merged = []
    for a, b in sorted(intervals):
        if merged and a <= merged[-1][1] + 1e-9:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    return merged


def trajectory_next_frame(trajectory, frame, normal_step, windows, earth_radius,
                          max_closeup_step, distance_fraction, dt):
    """Bestimmt das nächste Wiedergabebild auf der adaptiven Zeitachse.

    In der Nähe der Erde wird die Zeitlupe über Relativabstand und
    Relativgeschwindigkeit geregelt; Kontaktframes werden nicht übersprungen.

    Args:
        trajectory (Trajectory): Simulierter Verlauf.
        frame (float): Derzeit angezeigter Frameindex.
        normal_step (float): Standardsprung in Frameeinheiten.
        windows (list[tuple[float, float]]): Nahbereichsintervalle.
        earth_radius (float): Erdradius in m.
        max_closeup_step (float): Größter Nahbereichssprung in Frames.
        distance_fraction (float): Zulässiger Anteil des Relativabstands pro Bild.
        dt (float): Dauer eines Grundzeitschritts in s.

    Returns:
        float: Nächster Frameindex, höchstens bis zum Ende der Trajektorie.
    """
    from values import IMPACT_AFTERGLOW_SECONDS
    end = trajectory.frames[-1]
    step = normal_step
    for a, b in windows:
        if frame < a - 1e-9:
            return min(frame + step, a, end)
        if frame < b - 1e-9:
            current = trajectory.at(frame)
            k = trajectory.index(frame)
            relative = current[2:] - current[1]
            vel = trajectory.velocities[k, 2:] - trajectory.velocities[k, 1]
            distances = np.linalg.norm(relative, axis=1)
            speed = np.linalg.norm(vel, axis=1)
            allowed = distance_fraction * np.maximum(distances, earth_radius) / np.maximum(speed, 1e-30) / dt
            valid = allowed[np.isfinite(allowed)]
            step = min(max_closeup_step, float(np.min(valid)) if len(valid) else 3/dt)
            for event in trajectory.impacts:
                if event.frame - 1e-9 <= frame < event.frame + IMPACT_AFTERGLOW_SECONDS/dt - 1e-9:
                    step = min(step, 3/dt)
            upcoming = [e.frame for e in trajectory.impacts if frame + 1e-9 < e.frame <= b]
            return min(frame + max(step, 1e-8), b, end, *upcoming) if upcoming else min(frame + max(step, 1e-8), b, end)
    return min(frame + step, end)
