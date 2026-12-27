"""Contract 4: what a detector is given, and a possible defect exactly as it reported it."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from sips.contracts.alignment import AlignmentRecord
from sips.contracts.design import Design
from sips.contracts.geometry import Rect
from sips.contracts.image import ImageAsset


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
class DetectionRequest:
    """Everything a detector may look at.

    The AI model needs only the image. Comparing the scan with the design needs all three. When a
    detector needs something new, add an optional field here: the other detectors stay as they are.
    """

    image: ImageAsset
    design: Design | None = None
    alignment: AlignmentRecord | None = None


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
