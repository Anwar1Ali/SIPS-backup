"""One small made-up board: 40 x 25 mm, with its bottom left corner at (100, 50).

The top right corner is cut and the two sides are different, so a wrong flip is easy to see.
"""

import numpy as np

from sips.contracts import (
    AIResult,
    AlignmentMethod,
    AlignmentRecord,
    AlignmentStatus,
    Circle,
    DefectClass,
    Design,
    DesignElement,
    ElementType,
    ImageAsset,
    Layer,
    LayerRole,
    Point,
    Polygon,
    Rect,
    Shape,
    Side,
    Stroke,
    Transform,
)
from sips.samples.drawing import draw_shape

LEFT, BOTTOM, RIGHT, TOP = 100.0, 50.0, 140.0, 75.0
SCAN_DPI = 300
SCAN_MARGIN_MM = 5.0

GREEN = (40, 90, 60)
COPPER = (205, 140, 90)
BACKGROUND = (235, 235, 235)

BOARD_EDGE = (
    Point(LEFT, BOTTOM),
    Point(RIGHT, BOTTOM),
    Point(RIGHT, TOP - 5),
    Point(RIGHT - 5, TOP),
    Point(LEFT, TOP),
)

# The defects drawn on the scan, in board millimetres. The design does not have them.
OPEN_AT = Rect(113.6, 69.7, 114.4, 70.3)  # a cut in the first track of the top side
SPURIOUS_AT = Rect(130.6, 53.6, 131.4, 54.4)  # extra copper on the bottom side


def sample_design() -> Design:
    top_pads = [Circle(Point(105, y), 2.0) for y in (70, 65, 60)]
    top_pads += [Circle(Point(122, y), 2.0) for y in (70, 65, 60)]
    tracks = [Stroke((Point(105, y), Point(122, y)), 0.4) for y in (70, 65)]
    tracks.append(Stroke((Point(105, 60), Point(110, 55), Point(117, 55), Point(122, 60)), 0.4))
    region = Polygon((Point(127, 53), Point(137, 53), Point(137, 66), Point(127, 66)))
    hole_in_region = Circle(Point(132, 60), 3.0, dark=False)

    bottom_pads = [Circle(Point(105, 60), 2.0), Circle(Point(122, 70), 2.0)]
    bottom_track = Stroke((Point(105, 60), Point(105, 68), Point(107, 70), Point(122, 70)), 0.8)

    edge = Stroke((*BOARD_EDGE, BOARD_EDGE[0]), 0.1)

    return Design(
        design_id="sample",
        name="Sample board",
        source_format="sample",
        layers=(
            _layer(
                LayerRole.TOP_COPPER,
                *((ElementType.TRACK, track) for track in tracks),
                *((ElementType.PAD, pad) for pad in top_pads),
                (ElementType.REGION, region),
                (ElementType.REGION, hole_in_region),
            ),
            _layer(
                LayerRole.BOTTOM_COPPER,
                (ElementType.TRACK, bottom_track),
                *((ElementType.PAD, pad) for pad in bottom_pads),
            ),
            _layer(LayerRole.TOP_MASK, *(_mask_opening(pad) for pad in top_pads)),
            _layer(LayerRole.BOTTOM_MASK, *(_mask_opening(pad) for pad in bottom_pads)),
            _layer(LayerRole.OUTLINE, (ElementType.TRACK, edge)),
        ),
    )


def large_sample_design(columns: int = 160, rows: int = 160) -> Design:
    """A board as heavy as our biggest real one (about 25,000 elements), to test speed."""
    copper = [
        (
            ElementType.TRACK,
            Stroke((Point(x, y), Point(x + 0.4, y), Point(x + 0.6, y + 0.3)), 0.15),
        )
        for x in np.arange(columns).tolist()
        for y in np.arange(rows).tolist()
    ]
    corners = Rect(-1, -1, columns, rows).corners
    edge = Stroke((*corners, corners[0]), 0.1)
    return Design(
        design_id="large-sample",
        name="Large sample board",
        source_format="sample",
        layers=(
            _layer(LayerRole.TOP_COPPER, *copper),
            _layer(LayerRole.OUTLINE, (ElementType.TRACK, edge)),
        ),
    )


def sample_alignment(side: Side = Side.TOP) -> AlignmentRecord:
    """Where the sample board lies in its scan: straight, with a margin around it."""
    s = SCAN_DPI / 25.4  # pixels per millimetre
    margin = SCAN_MARGIN_MM * s
    if side == Side.TOP:
        board_to_image = Transform(a=s, b=0, c=0, d=-s, tx=margin - LEFT * s, ty=margin + TOP * s)
    else:
        # The board was turned over like a page, so its right edge is now on the left.
        board_to_image = Transform(a=-s, b=0, c=0, d=-s, tx=margin + RIGHT * s, ty=margin + TOP * s)
    return AlignmentRecord(
        alignment_id=f"sample-alignment-{side.value}",
        design_id="sample",
        image_id=f"sample-{side.value}",
        method=AlignmentMethod.AUTO,
        status=AlignmentStatus.GOOD,
        board_to_image=board_to_image,
        error_px=0.0,
    )


def sample_image(side: Side = Side.TOP) -> ImageAsset:
    """A drawn "scan" of a bare board, with one defect that the design does not have."""
    design = sample_design()
    transform = sample_alignment(side).board_to_image
    width = round((RIGHT - LEFT + 2 * SCAN_MARGIN_MM) * transform.scale)
    height = round((TOP - BOTTOM + 2 * SCAN_MARGIN_MM) * transform.scale)
    pixels = np.full((height, width, 3), BACKGROUND, dtype=np.uint8)
    draw_shape(pixels, Polygon(BOARD_EDGE), transform, GREEN)

    role = LayerRole.TOP_COPPER if side == Side.TOP else LayerRole.BOTTOM_COPPER
    for element in design.layer(role).elements:
        for shape in element.shapes:
            draw_shape(pixels, shape, transform, COPPER if shape.dark else GREEN)

    if side == Side.TOP:
        draw_shape(pixels, Polygon(OPEN_AT.corners), transform, GREEN)
    else:
        draw_shape(pixels, Polygon(SPURIOUS_AT.corners), transform, COPPER)

    return ImageAsset(
        image_id=f"sample-{side.value}",
        side=side,
        file_name=f"sample-{side.value}.png",
        pixels=pixels,
        dpi=SCAN_DPI,
    )


def sample_ai_results(side: Side = Side.TOP) -> list[AIResult]:
    """What a model would report for ``sample_image`` of the same side."""
    if side == Side.TOP:
        defect_class, place, confidence = DefectClass.OPEN, OPEN_AT, 0.91
    else:
        defect_class, place, confidence = DefectClass.SPURIOUS_COPPER, SPURIOUS_AT, 0.64
    return [
        AIResult(
            result_id=f"sample-{side.value}-1",
            image_id=f"sample-{side.value}",
            defect_class=defect_class,
            confidence=confidence,
            box_px=sample_alignment(side).board_to_image.apply_to_rect(place),
            model_version="sample",
        )
    ]


def _layer(role: LayerRole, *items: tuple[ElementType, Shape]) -> Layer:
    elements = tuple(
        DesignElement(f"{role.value}-{number}", element_type, (shape,))
        for number, (element_type, shape) in enumerate(items, start=1)
    )
    return Layer(role, f"sample-{role.value}", elements)


def _mask_opening(pad: Circle) -> tuple[ElementType, Shape]:
    """The opening in the solder mask is a little bigger than its pad."""
    return ElementType.PAD, Circle(pad.center, pad.diameter + 0.1)
