"""Contract 2: the scan of one side of a manufactured board."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from sips.contracts.design import Side


@dataclass(frozen=True, slots=True, eq=False)
class ImageAsset:
    """A scan as it came from the scanner: not cropped, not rotated, not mirrored.

    ``pixels`` has the shape (height, width, 3): 8-bit colours in the order red, green, blue.
    Careful: OpenCV reads images as blue, green, red.
    """

    image_id: str
    side: Side
    file_name: str
    pixels: np.ndarray
    dpi: float

    def __post_init__(self) -> None:
        if self.pixels.dtype != np.uint8 or self.pixels.ndim != 3 or self.pixels.shape[2] != 3:
            raise ValueError("pixels must be an 8-bit array with the shape (height, width, 3)")
        if self.dpi <= 0:
            raise ValueError("dpi must be more than 0")

    @property
    def width(self) -> int:
        return self.pixels.shape[1]

    @property
    def height(self) -> int:
        return self.pixels.shape[0]

    @property
    def pixels_per_mm(self) -> float:
        return self.dpi / 25.4
