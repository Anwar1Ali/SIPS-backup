"""Contract 3: how a scan sits on the design."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from sips.contracts.geometry import Transform


class AlignmentMethod(Enum):
    AUTO = "auto"
    MANUAL = "manual"  # the user marked matching points


class AlignmentStatus(Enum):
    GOOD = "good"
    WEAK = "weak"  # there is a result, but its error is too big to trust
    FAILED = "failed"  # there is no result


@dataclass(frozen=True, slots=True)
class AlignmentRecord:
    """The result of aligning one scan with one design.

    ``board_to_image`` turns board millimetres into scan pixels. Use its ``inverse()`` to go from
    a pixel to the board. For a scan of the bottom side it also mirrors, so no other code has to
    think about the flip.
    """

    alignment_id: str
    design_id: str
    image_id: str
    method: AlignmentMethod
    status: AlignmentStatus
    board_to_image: Transform | None  # None only when the alignment failed
    error_px: float | None  # the mean error, in pixels of the scan

    def __post_init__(self) -> None:
        failed = self.status == AlignmentStatus.FAILED
        if failed != (self.board_to_image is None) or failed != (self.error_px is None):
            raise ValueError("A failed alignment has no transform and no error; others have both")

    @property
    def error_mm(self) -> float | None:
        if self.board_to_image is None or self.error_px is None:
            return None
        return self.error_px / self.board_to_image.scale
