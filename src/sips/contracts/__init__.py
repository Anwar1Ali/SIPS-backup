"""The data that the parts of SIPS hand to each other.

Contracts import nothing from the other SIPS packages. A change here affects everyone, so tell
the team about it in the next meeting.

Every id of a design, image, alignment or result must be unique on every computer, not only on
this one: make it with ``uuid.uuid4()``, never with a counter. Then records from several stations
can be put together later.
"""

from sips.contracts.alignment import AlignmentMethod, AlignmentRecord, AlignmentStatus
from sips.contracts.design import (
    Design,
    DesignElement,
    DesignIssue,
    ElementType,
    IssueCode,
    Layer,
    LayerRole,
    Side,
)
from sips.contracts.detection import AIResult, DefectClass, DetectionRequest
from sips.contracts.geometry import Circle, Point, Polygon, Rect, Shape, Stroke, Transform
from sips.contracts.image import ImageAsset, ImageError, ImageErrorCode
from sips.contracts.interfaces import (
    IAIModelAdapter,
    IAlignmentService,
    IDesignSource,
    IImageSource,
)

__all__ = [
    "AIResult",
    "AlignmentMethod",
    "AlignmentRecord",
    "AlignmentStatus",
    "Circle",
    "DefectClass",
    "Design",
    "DesignElement",
    "DesignIssue",
    "DetectionRequest",
    "ElementType",
    "IAIModelAdapter",
    "IAlignmentService",
    "IDesignSource",
    "IImageSource",
    "ImageAsset",
    "ImageError",
    "ImageErrorCode",
    "IssueCode",
    "Layer",
    "LayerRole",
    "Point",
    "Polygon",
    "Rect",
    "Shape",
    "Side",
    "Stroke",
    "Transform",
]
