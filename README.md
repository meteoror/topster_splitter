# Topster splitter

The existing scripts split `topster.png` into either one 10x10 sticker sheet
(`10by10.py`) or four 5x5 sheets (`4_5by5.py`).

## Build a sheet from a folder of images

Run `python folder_images.py` to open a folder picker, or pass the image folder
directly:

```text
python folder_images.py "C:\path\to\my-images"
```

The script reads supported image files directly in that folder (not its
subfolders), sorted by filename. It center-crops non-square images, applies
EXIF orientation, composites transparency onto white, and fits each image to
the existing 250x250 cell. It supports PNG, JPEG, GIF, BMP, TIFF, and WebP
images. Unreadable images are skipped and reported. The 10x10 sheet supports
up to 100 readable images; unused cells remain white.

By default, the generated `design.png`, `cutlines.svg`, and square
`individual/sticker_NNN.png` images are saved in a `stickers_custom` folder
inside the selected image folder. To choose another destination:

```text
python folder_images.py "C:\path\to\my-images" --output "C:\path\to\output"
```

The original splitter scripts and their output folders are not changed.
