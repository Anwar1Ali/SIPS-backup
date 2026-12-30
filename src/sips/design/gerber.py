"""Reading Gerber files into a Design. Only imports sips.contracts and gerbonara."""

from __future__ import annotations

import math
import uuid
from collections.abc import Sequence
from pathlib import Path

from gerbonara import MM, GerberFile
from gerbonara import graphic_primitives as primitives
from gerbonara.graphic_objects import Arc, Flash, Line, Region

from sips.contracts import (
    Circle,
    Design,
    DesignElement,
    DesignIssue,
    ElementType,
    IssueCode,
    Layer,
    LayerRole,
    Point,
    Polygon,
    Shape,
    Stroke,
)

_LAYER_ROLES = (
    ("F_Cu", LayerRole.TOP_COPPER),
    ("B_Cu", LayerRole.BOTTOM_COPPER),
    ("F_Mask", LayerRole.TOP_MASK),
    ("B_Mask", LayerRole.BOTTOM_MASK),
    ("Edge_Cuts", LayerRole.OUTLINE),
)

_REQUIRED_ROLES = (
    LayerRole.TOP_COPPER,
    LayerRole.BOTTOM_COPPER,
    LayerRole.TOP_MASK,
    LayerRole.BOTTOM_MASK,
    LayerRole.OUTLINE,
)


class GerberDesignSource:
    """Read Gerber files and produce a Design. Implements IDesignSource."""

    def read(self, files: Sequence[Path]) -> Design:
        paths = [Path(p) for p in files]
        layers: list[Layer] = []
        issues: list[DesignIssue] = []

        for path in paths:
            role = _role_of(path.name)
            if role is LayerRole.UNKNOWN:
                issues.append(DesignIssue(IssueCode.LAYER_UNKNOWN, file_name=path.name))

            try:
                gerber = GerberFile.open(path)
            except Exception:
                issues.append(DesignIssue(IssueCode.FILE_DAMAGED, file_name=path.name))
                continue

            if not gerber.objects:
                issues.append(DesignIssue(IssueCode.FILE_EMPTY, file_name=path.name))
                continue

            scale = _scale_for(gerber)
            elements = tuple(_elements_of(role, gerber, scale))
            layers.append(Layer(role=role, file_name=path.name, elements=elements))

        present = {layer.role for layer in layers}
        for role in _REQUIRED_ROLES:
            if role not in present:
                issues.append(DesignIssue(IssueCode.LAYER_MISSING, role=role))

        return Design(
            design_id=str(uuid.uuid4()),
            name=paths[0].parent.name if paths else "design",
            source_format="gerber",
            layers=tuple(layers),
            issues=tuple(issues),
        )


def _role_of(file_name: str) -> LayerRole:
    for marker, role in _LAYER_ROLES:
        if marker in file_name:
            return role
    return LayerRole.UNKNOWN


def _is_millimeter(unit) -> bool:
    name = getattr(unit, "name", None) or str(unit)
    text = str(name).lower()
    return "millim" in text or text.strip() == "mm"


def _scale_for(gerber) -> float:
    unit = getattr(gerber, "unit", None)
    if unit is None:
        for obj in gerber.objects[:5]:
            ap = getattr(obj, "aperture", None) or getattr(obj, "tool", None)
            unit = getattr(ap, "unit", None) if ap is not None else None
            if unit is not None:
                break
    if unit is None:
        return 1.0
    return 1.0 if _is_millimeter(unit) else 25.4


def _elements_of(role: LayerRole, gerber, scale: float):
    for number, obj in enumerate(gerber.objects, start=1):
        shapes = _shapes_of(obj, scale)
        if not shapes:
            continue
        yield DesignElement(
            element_id=f"{role.value}-{number}",
            element_type=_type_of(obj),
            shapes=tuple(shapes),
            net_name=_net_name(obj),
            pad_name=_pad_name(obj),
        )


def _type_of(obj) -> ElementType:
    if isinstance(obj, Flash):
        return ElementType.PAD
    if isinstance(obj, Region):
        return ElementType.REGION
    return ElementType.TRACK


def _shapes_of(obj, scale: float) -> list[Shape]:
    dark = bool(getattr(obj, "polarity_dark", True))

    if isinstance(obj, Line):
        return [_line_stroke(obj, scale, dark)]

    if isinstance(obj, Arc):
        return [_arc_stroke(obj, scale, dark)]

    if isinstance(obj, Flash | Region):
        # gerbonara expands every aperture, macros included, into simple primitives in mm.
        return [_shape_of(primitive) for primitive in obj.to_primitives(unit=MM)]

    return []


def _aperture_width(aperture) -> float:
    for name in ("diameter", "w", "width"):
        value = getattr(aperture, name, None)
        if value:
            return float(value)
    return 0.0


def _line_stroke(line, scale: float, dark: bool) -> Stroke:
    width = _aperture_width(line.aperture) * scale
    return Stroke(
        points=(_point(line.p1, scale), _point(line.p2, scale)),
        width=width,
        dark=dark,
    )


def _arc_stroke(arc, scale: float, dark: bool, segments: int = 24) -> Stroke:
    width = _aperture_width(arc.aperture) * scale
    return Stroke(points=_arc_points(arc, scale, segments), width=width, dark=dark)


def _arc_points(arc, scale: float, segments: int) -> tuple[Point, ...]:
    points = _sample_arc(arc.center, arc.p1, arc.p2, arc.clockwise, segments)
    return tuple(_point(p, scale) for p in points)


def _sample_arc(center, p1, p2, clockwise: bool, segments: int = 24) -> list[tuple[float, float]]:
    cx, cy = center
    radius = math.hypot(p1[0] - cx, p1[1] - cy)
    start = math.atan2(p1[1] - cy, p1[0] - cx)
    end = math.atan2(p2[1] - cy, p2[0] - cx)
    if clockwise:
        while end >= start:
            end -= 2 * math.pi
    else:
        while end <= start:
            end += 2 * math.pi

    angles = (start + (end - start) * i / segments for i in range(segments + 1))
    return [(cx + radius * math.cos(t), cy + radius * math.sin(t)) for t in angles]


def _shape_of(primitive) -> Shape:
    dark = bool(primitive.polarity_dark)

    if isinstance(primitive, primitives.Circle):
        return Circle(Point(primitive.x, primitive.y), 2 * primitive.r, dark=dark)

    if isinstance(primitive, primitives.Line):  # round ends, as in an obround pad
        ends = (Point(primitive.x1, primitive.y1), Point(primitive.x2, primitive.y2))
        return Stroke(points=ends, width=primitive.width, dark=dark)

    points: list[tuple[float, float]] = []
    for p1, p2, (clockwise, center) in primitive.to_arc_poly().segments:
        if clockwise is None:
            points.extend((p1, p2))
        else:
            points.extend(_sample_arc(center, p1, p2, clockwise))
    unique = [p for i, p in enumerate(points) if i == 0 or p != points[i - 1]]
    return Polygon(points=tuple(Point(*p) for p in unique), dark=dark)


def _point(xy, scale: float) -> Point:
    return Point(xy[0] * scale, xy[1] * scale)


def _attrs_of(obj) -> dict:
    raw = getattr(obj, "attrs", None)
    return raw if isinstance(raw, dict) else {}


def _net_name(obj) -> str | None:
    net = _attrs_of(obj).get(".N")
    if net:
        return " ".join(str(part) for part in net)
    return None


def _pad_name(obj) -> str | None:
    pad = _attrs_of(obj).get(".P")
    if pad and len(pad) >= 2:
        return f"{pad[0]}.{pad[1]}"
    return None
