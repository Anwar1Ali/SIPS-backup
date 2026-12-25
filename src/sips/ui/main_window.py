"""The main window. It is empty for now: the design viewer will take the central area."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMainWindow


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SIPS")
        self.resize(1200, 800)

        # self.tr() marks a text for translation, so Arabic and English can be switched later.
        message = QLabel(self.tr("No design is open"))
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(message)
