from pathlib import Path

import pytest

from sips.contracts import AlignmentMethod, AlignmentRecord, AlignmentStatus, Side
from sips.samples import (
    FakeAIModelAdapter,
    FakeAlignmentService,
    FakeDesignSource,
    FakeImageSource,
    sample_ai_results,
)
from sips.workflow import InspectionWorkflow, StepNotReadyError


class FailingAlignmentService:
    def align(self, design, image):
        return AlignmentRecord(
            alignment_id="alignment-1",
            design_id=design.design_id,
            image_id=image.image_id,
            method=AlignmentMethod.AUTO,
            status=AlignmentStatus.FAILED,
            board_to_image=None,
            error_px=None,
        )


class RememberingDetector:
    def __init__(self):
        self.request = None

    def detect(self, request):
        self.request = request
        return []


def make_workflow(aligner=None, detectors=None):
    return InspectionWorkflow(
        design_source=FakeDesignSource(),
        image_from_file=lambda file: FakeImageSource(),
        alignment_service=aligner or FakeAlignmentService(),
        detectors=[FakeAIModelAdapter()] if detectors is None else detectors,
    )


def inspect(workflow, side):
    workflow.add_image_file(Path("scan.png"), side)
    workflow.align(side)
    workflow.confirm_alignment(side)
    return workflow.detect(side)


def test_the_second_side_keeps_the_results_of_the_first():
    workflow = make_workflow()
    workflow.open_design([Path("board.gtl")])

    inspect(workflow, Side.TOP)
    inspect(workflow, Side.BOTTOM)

    for side in Side:
        assert workflow.side(side).results == tuple(sample_ai_results(side))


def test_every_detector_gets_the_design_and_the_alignment():
    first, second = RememberingDetector(), RememberingDetector()
    workflow = make_workflow(detectors=[first, second])
    design = workflow.open_design([])

    assert inspect(workflow, Side.TOP) == ()

    current = workflow.side(Side.TOP)
    assert current.results == ()  # looked and found nothing, which is not None
    for detector in (first, second):
        assert detector.request.design is design
        assert detector.request.image is current.image
        assert detector.request.alignment is current.alignment


def test_steps_cannot_be_skipped():
    workflow = make_workflow()
    with pytest.raises(StepNotReadyError):
        workflow.add_image_file(Path("scan.png"), Side.TOP)
    workflow.open_design([])
    with pytest.raises(StepNotReadyError):
        workflow.align(Side.TOP)
    workflow.add_image_file(Path("scan.png"), Side.TOP)
    with pytest.raises(StepNotReadyError):
        workflow.confirm_alignment(Side.TOP)
    workflow.align(Side.TOP)
    with pytest.raises(StepNotReadyError):
        workflow.detect(Side.TOP)


def test_a_failed_alignment_cannot_be_confirmed():
    workflow = make_workflow(aligner=FailingAlignmentService())
    workflow.open_design([])
    workflow.add_image_file(Path("scan.png"), Side.TOP)
    workflow.align(Side.TOP)

    with pytest.raises(StepNotReadyError):
        workflow.confirm_alignment(Side.TOP)


def test_aligning_again_drops_the_old_results():
    workflow = make_workflow()
    workflow.open_design([])
    inspect(workflow, Side.TOP)

    workflow.align(Side.TOP)

    assert workflow.side(Side.TOP).results is None
    assert not workflow.side(Side.TOP).alignment_confirmed


def test_a_new_design_starts_from_nothing():
    workflow = make_workflow()
    workflow.open_design([])
    inspect(workflow, Side.TOP)

    workflow.open_design([])

    assert workflow.side(Side.TOP) is None
