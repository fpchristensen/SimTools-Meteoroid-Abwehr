"""Einstiegspunkt für die Qt-Simulation."""

import sys


def main(argv=None):
    """Startet die grafische Benutzeroberfläche.

    Args:
        argv (list[str] | None): Argumente ohne Skriptnamen. ``None`` verwendet
            ``sys.argv[1:]``.

    Returns:
        int: Rückgabewert der Qt-Ereignisschleife.
    """
    args = list(sys.argv[1:] if argv is None else argv)

    from PyQt6.QtWidgets import QApplication
    from aniUI import SimulationWindow

    app = QApplication([sys.argv[0], *args])
    window = SimulationWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
