import runpy

import pytest
from PySide6.QtWidgets import QApplication

from sips.app import build_workflow
from sips.ui.main_window import MainWindow


def test_the_window_opens():
    app = QApplication.instance() or QApplication([])
    window = MainWindow(build_workflow())

    window.show()
    app.processEvents()

    assert window.isVisible()
    window.close()


def test_python_m_sips_starts_the_application(monkeypatch):
    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr("sips.ui.app.QApplication", lambda arguments: app)
    monkeypatch.setattr(app, "exec", lambda: 0, raising=False)

    with pytest.raises(SystemExit) as stop:
        runpy.run_module("sips", run_name="__main__")

    assert stop.value.code == 0
