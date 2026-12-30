from pathlib import Path

from sips.contracts import IImageSource
from sips.design import GerberDesignSource
from sips.samples import (
    FakeAIModelAdapter,
    FakeAlignmentService,
    FakeImageSource,
)
from sips.ui.app import run
from sips.workflow import InspectionWorkflow


def image_from_file(file: Path) -> IImageSource:
    return FakeImageSource()


def build_workflow() -> InspectionWorkflow:
    """Every fake here is replaced by the real class when its story is done."""
    return InspectionWorkflow(
        design_source=GerberDesignSource(),
        image_from_file=image_from_file,
        alignment_service=FakeAlignmentService(),
        detectors=[FakeAIModelAdapter()],
    )


def main() -> int:

    return run(build_workflow())
