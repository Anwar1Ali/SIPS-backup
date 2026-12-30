"""The main window. It is empty for now: the design viewer will take the central area."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QFileDialog, QLabel, QMainWindow

from sips.contracts import ImageError, ImageErrorCode, Side
from sips.workflow import InspectionWorkflow


class MainWindow(QMainWindow):
    def __init__(self, workflow: InspectionWorkflow) -> None:
        super().__init__()
        self.workflow = workflow  # the only way from the screens to the rest of the system
        self.setWindowTitle("SIPS")
        self.resize(1200, 800)

        # self.tr() marks a text for translation, so Arabic and English can be switched later.
        self.message = QLabel(self.tr("No design is open"))
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(self.message)

        open_action = QAction(self.tr("Open Design…"), self)
        open_action.triggered.connect(self._open_design)
        file_menu = self.menuBar().addMenu(self.tr("File"))
        file_menu.addAction(open_action)

        self.scan_actions = []  # usable only after a design is open
        for side, text in (
            (Side.TOP, self.tr("Open Top Scan…")),
            (Side.BOTTOM, self.tr("Open Bottom Scan…")),
        ):
            action = file_menu.addAction(text)
            action.setEnabled(False)
            action.triggered.connect(lambda _=False, side=side: self._open_scan(side))
            self.scan_actions.append(action)

    def _open_design(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            self.tr("Open Gerber files"),
            str(Path.home()),
            self.tr("Gerber files (*.gtl *.gbl *.gts *.gbs *.gm1 *.gbr *.ger);;All files (*)"),
        )
        if not files:
            return

        design = self.workflow.open_design([Path(f) for f in files])
        for action in self.scan_actions:
            action.setEnabled(True)
        layers = ", ".join(layer.role.value for layer in design.layers) or "-"

        if design.board_rect is not None:
            board = f"{design.board_rect.width:.1f} × {design.board_rect.height:.1f} mm"
        else:
            board = self.tr("no outline (board size unknown)")

        issues = len(design.issues)
        self.message.setText(
            "\n".join(
                [
                    design.name,
                    f"layers: {layers}",
                    f"board: {board}",
                    f"issues: {issues}",
                ]
            )
        )

    def _open_scan(self, side: Side) -> None:
        file, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("Open scan"),
            str(Path.home()),
            self.tr("Images (*.png *.jpg *.jpeg *.tif *.tiff *.bmp)"),
        )
        if not file:
            return

        try:
            image = self.workflow.add_image_file(Path(file), side)
        except ImageError as error:
            reason = {
                ImageErrorCode.FILE_DAMAGED: self.tr("The image cannot be read"),
                ImageErrorCode.DPI_MISSING: self.tr("The image does not say its DPI"),
            }[error.code]
            self.message.setText(f"{reason}: {error.file_name}")
            return

        self.message.setText(
            f"{side.value}: {image.file_name}\n{image.width} × {image.height} px, {image.dpi:g} DPI"
        )
