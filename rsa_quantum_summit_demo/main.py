"""Application entrypoint for the RSA Quantum Summit desktop demo."""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("RSA Quantum Summit Demo")
    app.setOrganizationName("Quantum Security Company")

    window = MainWindow()
    window.showMaximized()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
