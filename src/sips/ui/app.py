"""Creates the Qt application and opens the main window."""

import sys

from PySide6.QtWidgets import QApplication

from sips.ui.main_window import MainWindow
from sips.workflow import InspectionWorkflow


def run(workflow: InspectionWorkflow) -> int:
    """Open the main window and return the exit code once the user closes it."""
    app = QApplication(sys.argv)
    window = MainWindow(workflow)
    window.show()
    return app.exec()
