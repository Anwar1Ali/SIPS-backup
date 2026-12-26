"""Draws shapes on an image, only to make the sample scans. It is slow and simple on purpose."""

import numpy as np

from sips.contracts import Circle, Polygon, Shape, Stroke, Transform


def draw_shape(
    pixels: np.ndarray, shape: Shape, board_to_image: Transform, color: tuple[int, int, int]
) -> None:
    """Colour every pixel whose centre is inside the shape."""
    height, width = pixels.shape[:2]
    # The board position of every pixel centre, computed with whole arrays instead of loops.
    column, row = np.meshgrid(np.arange(width) + 0.5, np.arange(height) + 0.5)
    back = board_to_image.inverse()
    x = back.a * column + back.b * row + back.tx
    y = back.c * column + back.d * row + back.ty

    match shape:
        case Circle():
            inside = np.hypot(x - shape.center.x, y - shape.center.y) <= shape.diameter / 2
        case Stroke():
            inside = np.zeros((height, width), dtype=bool)
            for start, end in zip(shape.points, shape.points[1:], strict=False):
                inside |= _distance_to_line(x, y, start, end) <= shape.width / 2
        case Polygon():
            inside = _inside_polygon(x, y, shape.points)
    pixels[inside] = color


def _distance_to_line(x, y, start, end):
    """The distance from every (x, y) to the line between two points."""
    dx, dy = end.x - start.x, end.y - start.y
    # How far along the line the nearest point is: 0 at the start, 1 at the end.
    along = np.clip(((x - start.x) * dx + (y - start.y) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(x - (start.x + along * dx), y - (start.y + along * dy))


def _inside_polygon(x, y, points):
    """A point is inside if a line from it to the right crosses the edges an odd number of times."""
    inside = np.zeros(x.shape, dtype=bool)
    for start, end in zip(points, points[1:] + points[:1], strict=True):
        if start.y == end.y:
            continue  # a flat edge is never crossed
        between = (start.y > y) != (end.y > y)
        crossing_x = start.x + (y - start.y) * (end.x - start.x) / (end.y - start.y)
        inside ^= between & (x < crossing_x)
    return inside
