"""Joins the parts of SIPS. This is the only file that knows which real class does each job.

To replace a part, write a class that fits its interface and change its line here.
"""

from pathlib import Path

from sips.contracts import IImageSource
from sips.samples import (
    FakeAIModelAdapter,
    FakeAlignmentService,
    FakeDesignSource,
    FakeImageSource,
)
from sips.ui.app import run
from sips.workflow import InspectionWorkflow


def image_from_file(file: Path) -> IImageSource:
    return FakeImageSource()


def build_workflow() -> InspectionWorkflow:
    """Every fake here is replaced by the real class when its story is done."""
    return InspectionWorkflow(
        design_source=FakeDesignSource(),
        image_from_file=image_from_file,
        alignment_service=FakeAlignmentService(),
        detectors=[FakeAIModelAdapter()],
    )


def main() -> int:
    return run(build_workflow())
