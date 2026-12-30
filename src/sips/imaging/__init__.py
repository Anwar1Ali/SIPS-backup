"""Loads board scans and aligns them with the design.

Implements ``IImageSource`` and ``IAlignmentService``.
"""

from sips.imaging.file_source import FileImageSource

__all__ = ["FileImageSource"]
