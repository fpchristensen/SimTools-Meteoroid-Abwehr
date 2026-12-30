"""Reproduziert beide Schrittweitentabellen für Leicht 03."""
import numpy as np
from classes_functions import create_bodies, catalog_settings, simulate_trajectory
from values import T


def vergleich():
    """Vergleicht gespeicherte Mittelpunktabstände mit adaptiven Schritten."""
    for methode, schritte in [('Euler-Cromer', (3600, 1800, 900)),
                               ('RK4', (3600, 1800, 900, 450))]:
        print(methode, ' | min | km | Tag | Differenz in cm')
        vorher = None
        for h in schritte:
            bodies = create_bodies([catalog_settings('leicht_03', 'A')])
            eingriff = 0
            aktionen = []
            if methode == 'RK4':
                eingriff = int(250.625 * 86400 / h)
                assert eingriff*h == 250.625*86400
                # 180 Grad in der Oberfläche entsprechen mathematisch 90 Grad.
                aktionen = [dict(target='A', frame=eingriff, angle=90, impulse=7e11)]
            tr = simulate_trajectory(bodies, int(T/h), h, aktionen, method=methode)
            index = np.flatnonzero(tr.frames >= eingriff)
            d = np.linalg.norm(tr.positions[index, 2]-tr.positions[index, 1], axis=1)
            k = d.argmin()
            tag = tr.frames[index[k]]*h/86400
            diff = '--' if vorher is None else f'{abs(d[k]-vorher)*100:.2f}'
            print(f'{h/60:g} | {d[k]/1000:.6f} | {tag:.5f} | {diff}', flush=True)
            vorher = d[k]


if __name__ == '__main__':
    vergleich()
