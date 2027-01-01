"""Helpers for presenting tightly packed 32-bit frames on Linux fbdev."""

from pathlib import Path

FB0_SYSFS = Path("/sys/class/graphics/fb0")
BYTES_PER_PIXEL = 4


def _read_pair(path):
    return tuple(map(int, path.read_text().strip().split(",")))


def framebuffer_size(width, height, sysfs=FB0_SYSFS):
    """Map all virtual rows, not just the first visible frame."""
    stride = int((sysfs / "stride").read_text())
    bpp = int((sysfs / "bits_per_pixel").read_text())
    virtual_width, virtual_height = _read_pair(sysfs / "virtual_size")

    if (
        bpp != 32
        or stride != width * BYTES_PER_PIXEL
        or virtual_width != width
        or virtual_height < height
    ):
        raise RuntimeError("Unsupported framebuffer configuration")
    return stride * virtual_height


def write_visible_frame(mapping, pixels, width, height, sysfs=FB0_SYSFS):
    """Write the frame to the currently displayed page, with bounds checks."""
    stride = int((sysfs / "stride").read_text())
    x, y = _read_pair(sysfs / "pan")
    frame_size = width * height * BYTES_PER_PIXEL
    offset = y * stride

    if (
        x != 0
        or y < 0
        or stride != width * BYTES_PER_PIXEL
        or len(pixels) != frame_size
        or offset + frame_size > len(mapping)
    ):
        raise RuntimeError("Unsupported framebuffer offset or frame size")

    mapping.seek(offset)
    mapping.write(pixels)
