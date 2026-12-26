"""Made-up data and fake services, so every part can be built before the others are ready.

Everything here describes the same small board, so the design, the scan, the alignment and the
detections fit each other. Nothing here reads a real file or measures anything: never use it to
judge how well SIPS works.
"""

from sips.samples.data import (
    large_sample_design,
    sample_ai_results,
    sample_alignment,
    sample_design,
    sample_image,
)
from sips.samples.services import (
    FakeAIModelAdapter,
    FakeAlignmentService,
    FakeDesignSource,
    FakeImageSource,
)

__all__ = [
    "FakeAIModelAdapter",
    "FakeAlignmentService",
    "FakeDesignSource",
    "FakeImageSource",
    "large_sample_design",
    "sample_ai_results",
    "sample_alignment",
    "sample_design",
    "sample_image",
]
