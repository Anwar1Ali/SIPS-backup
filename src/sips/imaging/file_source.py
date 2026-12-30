"""Reading the scan of a board from an image file."""

from __future__ import annotations

import uuid
from pathlib import Path

import numpy as np
from PIL import Image

from sips.contracts import ImageAsset, ImageError, ImageErrorCode, Side


class FileImageSource:
    """An image file made by a scanner or a camera. Implements IImageSource."""

    def __init__(self, path: Path) -> None:
        self._path = Path(path)

    def acquire(self, side: Side) -> ImageAsset:
        name = self._path.name
        try:
            with Image.open(self._path) as image:
                dpi = image.info.get("dpi")
                pixels = np.array(image.convert("RGB"), dtype=np.uint8)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
            raise ImageError(ImageErrorCode.FILE_DAMAGED, name) from error

        # Some formats write 0 or 1 when the resolution is unknown.
        if dpi is None or not float(dpi[0]) > 1:
            raise ImageError(ImageErrorCode.DPI_MISSING, name)

        return ImageAsset(
            image_id=str(uuid.uuid4()),
            side=side,
            file_name=name,
            pixels=pixels,
            dpi=round(float(dpi[0]), 2),  # PNG stores pixels per metre, so 600 reads as 599.999
        )
