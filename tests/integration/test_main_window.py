from PySide6.QtWidgets import QApplication

from sips.ui.main_window import MainWindow


def test_the_window_opens():
    app = QApplication.instance() or QApplication([])
    window = MainWindow()

    window.show()
    app.processEvents()

    assert window.isVisible()
    window.close()
