"""Contract 1: the design of a board, whatever file format it came from."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from sips.contracts.geometry import Point, Polygon, Rect, Shape, Stroke


class Side(Enum):
    TOP = "top"
    BOTTOM = "bottom"


class LayerRole(Enum):
    """What a layer is for. UNKNOWN means the user still has to say it."""

    TOP_COPPER = "top_copper"
    BOTTOM_COPPER = "bottom_copper"
    TOP_MASK = "top_mask"
    BOTTOM_MASK = "bottom_mask"
    OUTLINE = "outline"
    UNKNOWN = "unknown"


class ElementType(Enum):
    TRACK = "track"
    PAD = "pad"  # also vias: a Gerber file alone does not tell them apart
    REGION = "region"  # a filled copper area


@dataclass(frozen=True, slots=True)
class DesignElement:
    """One thing the designer drew. Most elements have one shape; a complex pad has several.

    ``net_name`` and ``pad_name`` say what the copper is connected to. Many Gerber files do not
    carry them, so every user of this class must also work when they are None.
    """

    element_id: str  # unique in the whole design, for example "top_copper-17"
    element_type: ElementType
    shapes: tuple[Shape, ...]
    net_name: str | None = None  # the electrical net, for example "GND"
    pad_name: str | None = None  # component and pin, for example "U9.2". Only pads have one.


@dataclass(frozen=True, slots=True)
class Layer:
    """One layer.

    ``elements`` keep the drawing order. In a mask layer, the shapes are the openings, that is,
    the places WITHOUT solder mask.
    """

    role: LayerRole
    file_name: str
    elements: tuple[DesignElement, ...]


class IssueCode(Enum):
    """A problem found while opening a design. The UI turns the code into a text to show."""

    FILE_DAMAGED = "file_damaged"
    FILE_EMPTY = "file_empty"
    LAYER_UNKNOWN = "layer_unknown"
    LAYER_MISSING = "layer_missing"
    FILE_DOES_NOT_FIT = "file_does_not_fit"


@dataclass(frozen=True, slots=True)
class DesignIssue:
    code: IssueCode
    file_name: str | None = None  # None when no file is involved, as for a missing layer
    role: LayerRole | None = None  # the layer that is missing


@dataclass(frozen=True, slots=True)
class Design:
    """The layers that could be read, and the problems found on the way."""

    design_id: str
    name: str
    source_format: str  # "gerber" for now
    layers: tuple[Layer, ...]
    issues: tuple[DesignIssue, ...] = ()

    def layer(self, role: LayerRole) -> Layer | None:
        """The layer with this role, or None if the design does not have it."""
        for layer in self.layers:
            if layer.role == role:
                return layer
        return None

    @property
    def board_rect(self) -> Rect | None:
        """The real edges of the board, or None if there is no outline.

        The edge is the middle of the outline's line, so the width of that line is not counted.
        """
        outline = self.layer(LayerRole.OUTLINE)
        if outline is None:
            return None
        points: list[Point] = []
        for element in outline.elements:
            for shape in element.shapes:
                if isinstance(shape, Stroke | Polygon):
                    points.extend(shape.points)
        return Rect.around(points) if points else None
