"""The data that the parts of SIPS hand to each other.

Contracts import nothing from the other SIPS packages. A change here affects everyone, so tell
the team about it in the next meeting.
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
from sips.contracts.image import ImageAsset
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
