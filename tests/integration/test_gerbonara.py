"""Checks that gerbonara works on this computer. The real reader will live in sips.design."""

from pathlib import Path

import pytest
from gerbonara import GerberFile
from gerbonara.utils import MM

GLASGOW = Path(__file__).parents[1] / "fixtures" / "glasgow"


def test_gerbonara_reads_the_board_outline():
    outline = GerberFile.open(GLASGOW / "board-Edge_Cuts.gm1")

    (min_x, min_y), (max_x, max_y) = outline.bounding_box(MM)

    # The board is 80 x 49 mm. gerbonara also counts the width of the outline's line, so its box
    # is a little bigger. Design.board_rect does not have this problem.
    assert max_x - min_x == pytest.approx(80, abs=0.2)
    assert max_y - min_y == pytest.approx(49, abs=0.2)
