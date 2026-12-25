"""Fake services: they ignore the files they are given and always return the sample board."""

from collections.abc import Sequence
from pathlib import Path

from sips.contracts import AIResult, AlignmentRecord, Design, ImageAsset, Side
from sips.samples.data import sample_ai_results, sample_alignment, sample_design, sample_image


class FakeDesignSource:
    def read(self, files: Sequence[Path]) -> Design:
        return sample_design()


class FakeImageSource:
    def load(self, file: Path, side: Side) -> ImageAsset:
        return sample_image(side)


class FakeAlignmentService:
    def align(self, design: Design, image: ImageAsset) -> AlignmentRecord:
        return sample_alignment(image.side)


class FakeAIModelAdapter:
    def detect(self, image: ImageAsset) -> list[AIResult]:
        return sample_ai_results(image.side)
