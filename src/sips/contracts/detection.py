"""Contract 4: a possible defect, exactly as the AI model reported it."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from sips.contracts.geometry import Rect


class DefectClass(Enum):
    """The eight classes, in the order and with the names used in the training data."""

    OPEN = "open"
    SHORT = "short"
    MOUSE_BITE = "mouse_bite"
    SPUR = "spur"
    SPURIOUS_COPPER = "spurious_copper"
    HOLE_PAD_DEFECT = "hole_pad_defect"
    PIN_HOLE = "pin_hole"
    SCRATCH_FOREIGN = "scratch_foreign"


@dataclass(frozen=True, slots=True)
class AIResult:
    """One detection. It never changes: the user's decision about it is stored separately.

    ``box_px`` is in pixels of the whole scan, not of the tile that the model looked at.
    """

    result_id: str
    image_id: str
    defect_class: DefectClass
    confidence: float  # from 0 to 1
    box_px: Rect
    model_version: str

    def __post_init__(self) -> None:
        if not 0 <= self.confidence <= 1:
            raise ValueError(f"confidence must be between 0 and 1, not {self.confidence}")
