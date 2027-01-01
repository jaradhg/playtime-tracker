import mmap
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "playtime_tracker"))
from framebuffer import framebuffer_size, write_visible_frame


class FramebufferTests(unittest.TestCase):
    width = 640
    height = 480
    stride = 2560
    frame_size = stride * height

    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.sysfs = Path(self.tempdir.name)
        self.set_layout("640,960", "32", "2560", "0,480")
        self.pixels = b"\xab" * self.frame_size

    def set_layout(self, virtual_size, bpp, stride, pan):
        for name, value in {
            "virtual_size": virtual_size,
            "bits_per_pixel": bpp,
            "stride": stride,
            "pan": pan,
        }.items():
            (self.sysfs / name).write_text(value + "\n")

    def size(self):
        return framebuffer_size(self.width, self.height, self.sysfs)

    def write_frame(self, mapping, pixels=None):
        write_visible_frame(mapping, self.pixels if pixels is None else pixels,
                            self.width, self.height, self.sysfs)

    def test_single_buffer_at_zero(self):
        self.set_layout("640,480", "32", "2560", "0,0")
        self.assertEqual(self.size(), self.frame_size)
        with mmap.mmap(-1, self.size()) as mapping:
            self.write_frame(mapping)
            self.assertEqual(mapping[:], self.pixels)

    def test_second_page_only(self):
        self.assertEqual(self.size(), 2 * self.frame_size)
        with mmap.mmap(-1, self.size()) as mapping:
            self.write_frame(mapping)
            self.assertEqual(mapping[:self.frame_size], b"\0" * self.frame_size)
            self.assertEqual(mapping[self.frame_size:], self.pixels)

    def test_double_buffer_first_page(self):
        (self.sysfs / "pan").write_text("0,0")
        with mmap.mmap(-1, self.size()) as mapping:
            self.write_frame(mapping)
            self.assertEqual(mapping[:self.frame_size], self.pixels)
            self.assertEqual(mapping[self.frame_size:], b"\0" * self.frame_size)

    def test_pan_change_between_paints(self):
        with mmap.mmap(-1, self.size()) as mapping:
            self.write_frame(mapping)
            (self.sysfs / "pan").write_text("0,0")
            new_pixels = b"\xcd" * self.frame_size
            self.write_frame(mapping, new_pixels)
            self.assertEqual(mapping[:self.frame_size], new_pixels)
            self.assertEqual(mapping[self.frame_size:], self.pixels)

    def test_rejects_unexpected_layouts(self):
        for geometry, bpp, stride in (
            ("640,960", "16", "1280"),
            ("640,960", "32", "2600"),
            ("800,960", "32", "3200"),
            ("640,479", "32", "2560"),
        ):
            with self.subTest(geometry=geometry, bpp=bpp, stride=stride):
                self.set_layout(geometry, bpp, stride, "0,0")
                with self.assertRaises(RuntimeError):
                    self.size()

    def test_invalid_pan_does_not_write(self):
        for pan in ("1,0", "0,-1", "0,481", "0,960"):
            with self.subTest(pan=pan):
                (self.sysfs / "pan").write_text(pan)
                with mmap.mmap(-1, self.size()) as mapping:
                    with self.assertRaises(RuntimeError):
                        self.write_frame(mapping)
                    self.assertEqual(mapping[:], b"\0" * len(mapping))

    def test_changed_stride_does_not_write(self):
        with mmap.mmap(-1, self.size()) as mapping:
            (self.sysfs / "stride").write_text("1280")
            with self.assertRaises(RuntimeError):
                self.write_frame(mapping)
            self.assertEqual(mapping[:], b"\0" * len(mapping))

    def test_wrong_frame_length_does_not_write(self):
        with mmap.mmap(-1, self.size()) as mapping:
            with self.assertRaises(RuntimeError):
                self.write_frame(mapping, b"x")
            self.assertEqual(mapping[:], b"\0" * len(mapping))

    def test_short_mapping_does_not_write(self):
        with mmap.mmap(-1, self.frame_size) as mapping:
            with self.assertRaises(RuntimeError):
                self.write_frame(mapping)
            self.assertEqual(mapping[:], b"\0" * len(mapping))


if __name__ == "__main__":
    unittest.main()
