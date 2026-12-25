"""The one coordinate system of SIPS, and the shapes drawn in it.

Board coordinates, used by every part of the system:
    * the unit is the millimetre;
    * X grows to the right and Y grows UP;
    * the board is always seen from its TOP side, for the bottom layers too;
    * the origin is the one in the design files, so a board rarely starts at (0, 0).

Image coordinates, used only for a position inside a scan:
    * the unit is the pixel;
    * (0, 0) is the top left corner of the image, and Y grows DOWN.

A ``Transform`` is the only way to go from one to the other. See docs/coordinates.md.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True, slots=True)
class Rect:
    """An upright rectangle, in millimetres or in pixels."""

    min_x: float
    min_y: float
    max_x: float
    max_y: float

    def __post_init__(self) -> None:
        if self.min_x > self.max_x or self.min_y > self.max_y:
            raise ValueError(f"The minimum is bigger than the maximum: {self}")

    @classmethod
    def around(cls, points: Iterable[Point]) -> Rect:
        """The smallest rectangle that contains all the points."""
        points = list(points)
        if not points:
            raise ValueError("A rectangle needs at least one point")
        xs = [p.x for p in points]
        ys = [p.y for p in points]
        return cls(min(xs), min(ys), max(xs), max(ys))

    @property
    def width(self) -> float:
        return self.max_x - self.min_x

    @property
    def height(self) -> float:
        return self.max_y - self.min_y

    @property
    def center(self) -> Point:
        return Point((self.min_x + self.max_x) / 2, (self.min_y + self.max_y) / 2)

    @property
    def corners(self) -> tuple[Point, Point, Point, Point]:
        return (
            Point(self.min_x, self.min_y),
            Point(self.max_x, self.min_y),
            Point(self.max_x, self.max_y),
            Point(self.min_x, self.max_y),
        )


@dataclass(frozen=True, slots=True)
class Transform:
    """Moves points from one coordinate system to another.

    It can shift, scale, rotate and mirror, all at once::

        new_x = a * x + b * y + tx
        new_y = c * x + d * y + ty
    """

    a: float
    b: float
    c: float
    d: float
    tx: float
    ty: float

    def __post_init__(self) -> None:
        if self._determinant == 0:
            raise ValueError("This transform squashes the board into a line and cannot be undone")

    @property
    def _determinant(self) -> float:
        return self.a * self.d - self.b * self.c

    def apply(self, point: Point) -> Point:
        return Point(
            self.a * point.x + self.b * point.y + self.tx,
            self.c * point.x + self.d * point.y + self.ty,
        )

    def apply_to_rect(self, rect: Rect) -> Rect:
        """The upright rectangle around the moved corners. It grows if there is a rotation."""
        return Rect.around(self.apply(corner) for corner in rect.corners)

    def inverse(self) -> Transform:
        """The transform that goes back: ``t.inverse().apply(t.apply(p))`` is ``p``."""
        det = self._determinant
        a, b, c, d = self.d / det, -self.b / det, -self.c / det, self.a / det
        return Transform(a, b, c, d, -(a * self.tx + b * self.ty), -(c * self.tx + d * self.ty))

    @property
    def scale(self) -> float:
        """How long one unit becomes. From board to image, this is pixels per millimetre."""
        return math.sqrt(abs(self._determinant))


@dataclass(frozen=True, slots=True)
class Stroke:
    """A line with a width and round ends, through two or more points. A curve has many points."""

    points: tuple[Point, ...]
    width: float
    dark: bool = True


@dataclass(frozen=True, slots=True)
class Circle:
    center: Point
    diameter: float
    dark: bool = True


@dataclass(frozen=True, slots=True)
class Polygon:
    """A filled area. The last point connects back to the first one."""

    points: tuple[Point, ...]
    dark: bool = True


# ``dark`` is Gerber's word. True adds material; False erases what was drawn before it in the same
# layer. So a layer must be drawn in order, from its first element to its last.
Shape = Stroke | Circle | Polygon
