import numpy as np
import pytest
from PIL import Image

from sips.contracts import ImageError, ImageErrorCode, Side
from sips.imaging import FileImageSource


@pytest.mark.parametrize("suffix", ["png", "jpg", "tif", "bmp"])
def test_reads_pixels_and_dpi(tmp_path, suffix):
    file = tmp_path / f"scan.{suffix}"
    Image.new("RGB", (40, 20), (200, 10, 10)).save(file, dpi=(600, 600))

    asset = FileImageSource(file).acquire(Side.BOTTOM)

    assert (asset.width, asset.height, asset.side) == (40, 20, Side.BOTTOM)
    assert asset.dpi == pytest.approx(600, abs=0.1)
    red, green, blue = asset.pixels[0, 0].astype(int)
    assert red > 180 and green < 40 and blue < 40  # red first, not blue


def test_grey_scan_becomes_three_channels(tmp_path):
    file = tmp_path / "scan.png"
    Image.new("L", (8, 4), 128).save(file, dpi=(300, 300))

    asset = FileImageSource(file).acquire(Side.TOP)

    assert asset.pixels.shape == (4, 8, 3)
    assert asset.pixels.dtype == np.uint8


@pytest.mark.parametrize(
    ("content", "code"),
    [(b"not an image", ImageErrorCode.FILE_DAMAGED), (None, ImageErrorCode.DPI_MISSING)],
)
def test_unusable_file_gives_a_code(tmp_path, content, code):
    file = tmp_path / "scan.png"
    if content is None:
        Image.new("RGB", (8, 8)).save(file)
    else:
        file.write_bytes(content)

    with pytest.raises(ImageError) as caught:
        FileImageSource(file).acquire(Side.TOP)

    assert caught.value.code is code
