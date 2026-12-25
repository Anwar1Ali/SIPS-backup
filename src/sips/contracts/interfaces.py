"""What each part of the system can be asked to do.

A Protocol lists methods without writing them. Any class that has the same methods fits, so the
fake services in sips.samples can be replaced by the real ones without changing the caller.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from sips.contracts.alignment import AlignmentRecord
from sips.contracts.design import Design, Side
from sips.contracts.detection import AIResult
from sips.contracts.image import ImageAsset


class IDesignSource(Protocol):
    def read(self, files: Sequence[Path]) -> Design:
        """Read the design files. A bad file becomes an issue in the design, not an exception."""
        ...


class IImageSource(Protocol):
    def load(self, file: Path, side: Side) -> ImageAsset:
        """Load the scan of one side of a board."""
        ...


class IAlignmentService(Protocol):
    def align(self, design: Design, image: ImageAsset) -> AlignmentRecord:
        """Find how the scan sits on the design. A failure is a record with the status FAILED."""
        ...


class IAIModelAdapter(Protocol):
    def detect(self, image: ImageAsset) -> list[AIResult]:
        """Find the possible defects in a scan."""
        ...
