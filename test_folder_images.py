import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from folder_images import CELL, SIZE, STICKER, process_folder


class ProcessFolderTests(unittest.TestCase):
    def test_center_crops_images_and_uses_existing_grid_layout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input"
            output = root / "output"
            source.mkdir()

            image = Image.new("RGB", (400, 200), "red")
            image.paste("blue", (200, 0, 400, 200))
            image.save(source / "one.png")
            Image.new("RGB", (100, 100), "green").save(source / "two.jpg")

            count, skipped = process_folder(source, output)

            self.assertEqual(count, 2)
            self.assertEqual(skipped, [])
            with Image.open(output / "design.png") as sheet:
                self.assertEqual(sheet.size, (SIZE, SIZE))
                self.assertEqual(sheet.getpixel((50, CELL // 2)), (255, 0, 0))
                green = sheet.getpixel((CELL + 50, CELL // 2))
                error = max(
                    abs(channel - target)
                    for channel, target in zip(green, (0, 128, 0))
                )
                self.assertLessEqual(error, 10)
                self.assertEqual(
                    sheet.getpixel((CELL * 2 + 50, CELL // 2)), (255, 255, 255)
                )

            with Image.open(output / "individual" / "sticker_001.png") as sticker:
                self.assertEqual(sticker.size, (CELL, CELL))
                self.assertEqual(sticker.getpixel((0, CELL // 2)), (255, 0, 0))
                self.assertEqual(sticker.getpixel((CELL - 1, CELL // 2)), (0, 0, 255))

            cutlines = (output / "cutlines.svg").read_text(encoding="utf-8")
            self.assertIn(f'width="{STICKER}" height="{STICKER}"', cutlines)
            self.assertEqual(cutlines.count("<rect "), 2)

    def test_skips_corrupt_files_and_removes_stale_generated_stickers(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input"
            output = root / "output"
            source.mkdir()
            (source / "bad.png").write_text("not an image", encoding="utf-8")
            Image.new("RGB", (20, 10), "yellow").save(source / "good.png")
            individual = output / "individual"
            individual.mkdir(parents=True)
            Image.new("RGB", (CELL, CELL)).save(individual / "sticker_099.png")

            count, skipped = process_folder(source, output)

            self.assertEqual(count, 1)
            self.assertEqual(skipped, ["bad.png"])
            self.assertTrue((individual / "sticker_001.png").exists())
            self.assertFalse((individual / "sticker_099.png").exists())

    def test_rejects_more_than_one_hundred_readable_images(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input"
            source.mkdir()
            for index in range(101):
                Image.new("RGB", (1, 1)).save(source / f"{index:03}.png")

            with self.assertRaisesRegex(ValueError, "at most 100"):
                process_folder(source, root / "output")

    def test_randomize_flag_shuffles_image_placement(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input"
            source.mkdir()
            Image.new("RGB", (10, 10), "red").save(source / "a.png")
            Image.new("RGB", (10, 10), "blue").save(source / "b.png")

            with patch(
                "folder_images.random.shuffle",
                side_effect=lambda paths: paths.reverse(),
            ) as shuffle:
                process_folder(source, root / "output", randomize=True)

            shuffle.assert_called_once()
            with Image.open(
                root / "output" / "individual" / "sticker_001.png"
            ) as first:
                self.assertEqual(first.getpixel((CELL // 2, CELL // 2)), (0, 0, 255))


if __name__ == "__main__":
    unittest.main()
