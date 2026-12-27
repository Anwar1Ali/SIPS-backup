"""The fake services must work together exactly as the real ones will."""

from pathlib import Path

import pytest

from sips.contracts import (
    DetectionRequest,
    IAIModelAdapter,
    IAlignmentService,
    IDesignSource,
    IImageSource,
    Point,
    Side,
)
from sips.samples import (
    FakeAIModelAdapter,
    FakeAlignmentService,
    FakeDesignSource,
    FakeImageSource,
    sample_alignment,
    sample_image,
)
from sips.samples.data import COPPER, GREEN, OPEN_AT, SPURIOUS_AT


def color_at(side: Side, board_point: Point) -> tuple[int, int, int]:
    """The colour of the scan at a position given in board millimetres."""
    pixel = sample_alignment(side).board_to_image.apply(board_point)
    return tuple(sample_image(side).pixels[int(pixel.y), int(pixel.x)].tolist())


@pytest.mark.parametrize("side, defect", [(Side.TOP, OPEN_AT), (Side.BOTTOM, SPURIOUS_AT)])
def test_from_files_to_a_defect_on_the_board(side, defect):
    design_source: IDesignSource = FakeDesignSource()
    image_source: IImageSource = FakeImageSource()
    aligner: IAlignmentService = FakeAlignmentService()
    model: IAIModelAdapter = FakeAIModelAdapter()

    design = design_source.read([Path("board.gtl")])
    image = image_source.acquire(side)
    alignment = aligner.align(design, image)
    result = model.detect(DetectionRequest(image, design, alignment))[0]
    place = alignment.board_to_image.inverse().apply_to_rect(result.box_px)

    assert result.image_id == alignment.image_id == image.image_id
    assert (place.center.x, place.center.y) == pytest.approx((defect.center.x, defect.center.y))


def test_a_known_pad_is_in_the_right_place_on_both_sides():
    # The top side has a pad at (105, 70). The bottom side has one at (122, 70).
    assert color_at(Side.TOP, Point(105, 70)) == COPPER
    assert color_at(Side.BOTTOM, Point(122, 70)) == COPPER


def test_the_bottom_side_is_mirrored_in_its_scan():
    near_the_left_edge = Point(101, 60)

    top = sample_alignment(Side.TOP).board_to_image.apply(near_the_left_edge)
    bottom = sample_alignment(Side.BOTTOM).board_to_image.apply(near_the_left_edge)

    middle = sample_image().width / 2
    assert top.x < middle < bottom.x
    assert top.y == bottom.y


def test_the_scans_show_their_defects():
    assert color_at(Side.TOP, OPEN_AT.center) == GREEN  # the design has copper here
    assert color_at(Side.BOTTOM, SPURIOUS_AT.center) == COPPER  # the design has none here
