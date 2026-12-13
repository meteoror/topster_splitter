# pseudo-topster splitter

this began as a tool to export sheets of images from (site) into sticker sheets for acggoods, but now it's more of a moodboard-maker thing. no ui yet, however, which i'll probably make a new project for anyways

## sheet from a folder of images

run `python folder_images.py` to open a folder picker, or pass the image folder directly, like so:

```text
python folder_images.py "C:\path\to\my-images"
```

add `--randomize` to shuffle the images before placing them on the sheet:

```text
python folder_images.py "C:\path\to\my-images" --randomize
```

the script reads supported image files directly in that folder (not its subfolders), sorted by filename by default (w/ `--randomize`, it shuffles that order). center-crops non-square images, applies EXIF orientation, composites transparency onto white, and fits each image to an existing 250x250 cell. the board grows in 250px increments and uses the smallest square grid that fits (spare cells r white/empty) 

supports PNG, JPEG, GIF, BMP, TIFF, and WebP

the generated `design.png`, `cutlines.svg`, and square `individual/sticker_NNN.png` images are saved in a `stickers_custom` folder inside the selected image folder. you can however pass

```text
python folder_images.py "C:\path\to\my-images" --output "C:\path\to\output"
```

pass `--moodboard_only` to create only `design.png`; it removes generated individual sticker images and `cutlines.svg` from the output folder, aka for moodboards-only (get it):

```text
python folder_images.py "C:\path\to\my-images" --moodboard_only
```

other program is for the like hyperspecific purposes i had previously  
