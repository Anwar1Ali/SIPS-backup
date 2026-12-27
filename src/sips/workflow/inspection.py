"""Leads one board from its design files to its possible defects.

It knows the contracts only. It does not know which file format, scanner, model or screen is used:
sips.app gives it those.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from sips.contracts import (
    AIResult,
    AlignmentRecord,
    AlignmentStatus,
    Design,
    DetectionRequest,
    IAIModelAdapter,
    IAlignmentService,
    IDesignSource,
    IImageSource,
    ImageAsset,
    Side,
)


class StepNotReadyError(Exception):
    """A step was asked for before the step it depends on. This is a mistake in the caller."""


@dataclass(frozen=True, slots=True)
class SideInspection:
    """How far the inspection of one side has come. None means: not done yet."""

    image: ImageAsset
    alignment: AlignmentRecord | None = None
    alignment_confirmed: bool = False
    results: tuple[AIResult, ...] | None = None  # empty means: looked, and found nothing


class InspectionWorkflow:
    def __init__(
        self,
        *,
        design_source: IDesignSource,
        image_from_file: Callable[[Path], IImageSource],
        alignment_service: IAlignmentService,
        detectors: Sequence[IAIModelAdapter],
    ) -> None:
        self._design_source = design_source
        self._image_from_file = image_from_file
        self._alignment_service = alignment_service
        self._detectors = tuple(detectors)
        self._design: Design | None = None
        self._sides: dict[Side, SideInspection] = {}

    @property
    def design(self) -> Design | None:
        return self._design

    def side(self, side: Side) -> SideInspection | None:
        """What is known about this side, or None if it has no image yet."""
        return self._sides.get(side)

    def open_design(self, files: Sequence[Path]) -> Design:
        """Open a design. The images and results of the design before it are dropped."""
        design = self._design_source.read(files)
        self._design = design
        self._sides = {}
        return design

    def add_image_file(self, file: Path, side: Side) -> ImageAsset:
        return self.add_image(self._image_from_file(file), side)

    def add_image(self, source: IImageSource, side: Side) -> ImageAsset:
        """Take the image of one side. It replaces an older one; the other side is not touched."""
        self._require_design()
        image = source.acquire(side)
        self._sides[side] = SideInspection(image)
        return image

    def align(self, side: Side) -> AlignmentRecord:
        """Align the image with the design. The user still has to confirm the result."""
        design, current = self._require_design(), self._require_image(side)
        alignment = self._alignment_service.align(design, current.image)
        self._sides[side] = SideInspection(current.image, alignment)
        return alignment

    def confirm_alignment(self, side: Side) -> None:
        current = self._require_image(side)
        if current.alignment is None or current.alignment.status == AlignmentStatus.FAILED:
            raise StepNotReadyError("There is no alignment to confirm")
        self._sides[side] = replace(current, alignment_confirmed=True)

    def detect(self, side: Side) -> tuple[AIResult, ...]:
        """Ask every detector about this side. The alignment must be confirmed first."""
        design, current = self._require_design(), self._require_image(side)
        if not current.alignment_confirmed:
            raise StepNotReadyError("Confirm the alignment before looking for defects")
        request = DetectionRequest(current.image, design, current.alignment)
        results = tuple(r for detector in self._detectors for r in detector.detect(request))
        self._sides[side] = replace(current, results=results)
        return results

    def _require_design(self) -> Design:
        if self._design is None:
            raise StepNotReadyError("Open a design first")
        return self._design

    def _require_image(self, side: Side) -> SideInspection:
        if side not in self._sides:
            raise StepNotReadyError(f"Add an image of the {side.value} side first")
        return self._sides[side]
