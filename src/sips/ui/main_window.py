"""The main window. It is empty for now: the design viewer will take the central area."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMainWindow

from sips.workflow import InspectionWorkflow


class MainWindow(QMainWindow):
    def __init__(self, workflow: InspectionWorkflow) -> None:
        super().__init__()
        self.workflow = workflow  # the only way from the screens to the rest of the system
        self.setWindowTitle("SIPS")
        self.resize(1200, 800)

        # self.tr() marks a text for translation, so Arabic and English can be switched later.
        message = QLabel(self.tr("No design is open"))
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(message)
