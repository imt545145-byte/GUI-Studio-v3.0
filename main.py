import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QIcon
from pathlib import Path
from studio import theme
from studio.app import GUIStudio, APP


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP)
    app.setStyle("Fusion")
    app.setStyleSheet(theme.QSS)
    win = GUIStudio()
    icon = Path(__file__).resolve().parent / "assets" / "brand" / "gui-studio-mark.png"
    if icon.is_file():
        win.setWindowIcon(QIcon(str(icon)))
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
