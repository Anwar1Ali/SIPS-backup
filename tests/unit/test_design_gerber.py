from pathlib import Path

import pytest

from sips.contracts import IssueCode, LayerRole
from sips.design import GerberDesignSource

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "glasgow"

MINIMAL_GERBER = """G04 minimal *
%FSLAX24Y24*%
%MOMM*%
%ADD10C,0.1*%
D10*
X0Y0D02*
X10000Y0D01*
M02*
"""


def _files():
    return sorted(FIXTURES.glob("*.g*"))


def test_glasgow_design_has_all_five_layers_and_no_issues():
    design = GerberDesignSource().read(_files())

    assert design.source_format == "gerber"
    assert design.issues == ()

    roles = {layer.role for layer in design.layers}
    assert roles == {
        LayerRole.TOP_COPPER,
        LayerRole.BOTTOM_COPPER,
        LayerRole.TOP_MASK,
        LayerRole.BOTTOM_MASK,
        LayerRole.OUTLINE,
    }


def test_glasgow_board_rect_is_80_by_49():
    design = GerberDesignSource().read(_files())
    rect = design.board_rect

    assert rect is not None
    assert rect.width == pytest.approx(80, abs=0.2)
    assert rect.height == pytest.approx(49, abs=0.2)


def test_unknown_layer_produces_an_issue(tmp_path):
    fake = tmp_path / "board-Unknown.gbr"
    fake.write_text(MINIMAL_GERBER, encoding="utf-8")

    design = GerberDesignSource().read([fake])

    codes = {issue.code for issue in design.issues}
    assert IssueCode.LAYER_UNKNOWN in codes
