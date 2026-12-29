"""Einstiegspunkt für die Qt-Simulation und die enthaltenen Physiktests.

Aufruf aus dem Projektordner:
    ``python main.py`` startet die Oberfläche.
    ``python main.py --test`` führt die Tests ohne Qt aus.
"""

import importlib
import sys


TEST_MODULES = (
    "tests.test_closeup",
    "tests.test_adaptive",
)


def run_tests():
    """Importiert beide Physiktestmodule und führt deren ``main``-Funktionen aus.

    Returns:
        int: ``0``, wenn beide Testmodule erfolgreich abgeschlossen wurden.

    Raises:
        AssertionError: Wenn eine Testbedingung fehlschlägt.
        ImportError: Wenn ein Testmodul oder ein importiertes Symbol fehlt.
    """
    print("=== SimTools: Physiktests ===", flush=True)
    for module_name in TEST_MODULES:
        print(f"\n--- {module_name} ---", flush=True)
        test_module = importlib.import_module(module_name)
        test_module.main()
    print("\n=== Alle enthaltenen Tests erfolgreich! ===", flush=True)
    return 0


def main(argv=None):
    """Startet die Oberfläche oder führt beim Argument ``--test`` die Tests aus.

    Qt wird erst beim Start der Oberfläche importiert.

    Args:
        argv (list[str] | None): Argumente ohne Skriptnamen. ``None`` verwendet
            ``sys.argv[1:]``.

    Returns:
        int: Rückgabewert der Qt-Ereignisschleife, ``0`` bei erfolgreichen
            Tests oder ``2`` bei einer fehlerhaften Kombination mit ``--test``.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["--test"]:
        return run_tests()

    if "--test" in args:
        print("Bitte --test ohne weitere Argumente verwenden.", file=sys.stderr)
        return 2

    from PyQt6.QtWidgets import QApplication
    from aniUI import SimulationWindow

    app = QApplication([sys.argv[0], *args])
    window = SimulationWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
