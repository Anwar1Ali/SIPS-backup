from dataclasses import replace

import numpy as np
import pytest

from sips.contracts import (
    AlignmentStatus,
    DesignElement,
    ElementType,
    ImageAsset,
    LayerRole,
    Side,
)
from sips.samples import sample_ai_results, sample_alignment, sample_design


def test_board_size_does_not_count_the_width_of_the_outline():
    board = sample_design().board_rect

    assert (board.width, board.height) == (40, 25)


def test_a_design_without_an_outline_has_no_board_rect():
    design = sample_design()
    without_outline = tuple(x for x in design.layers if x.role != LayerRole.OUTLINE)

    assert replace(design, layers=without_outline).board_rect is None


def test_net_and_pad_names_are_optional():
    # Many Gerber files have no names, so a reader must be able to leave them out.
    element = DesignElement("top_copper-1", ElementType.PAD, ())

    assert element.net_name is None
    assert element.pad_name is None


def test_alignment_error_in_millimetres():
    # The limit in chapter 1 is 5 pixels. At 1200 dpi that is about 0.106 mm.
    record = sample_alignment()
    at_1200_dpi = replace(record.board_to_image, a=1200 / 25.4, d=-1200 / 25.4)

    record = replace(record, board_to_image=at_1200_dpi, error_px=5)

    assert record.error_mm == pytest.approx(0.1058, abs=0.0001)


def test_a_failed_alignment_cannot_carry_a_transform():
    with pytest.raises(ValueError):
        replace(sample_alignment(), status=AlignmentStatus.FAILED)


def test_an_image_must_have_three_colours():
    gray = np.zeros((10, 10), dtype=np.uint8)

    with pytest.raises(ValueError):
        ImageAsset("1", Side.TOP, "scan.png", gray, dpi=1200)


def test_confidence_is_between_0_and_1():
    with pytest.raises(ValueError):
        replace(sample_ai_results()[0], confidence=91)
