from PIL import Image
from pathlib import Path

SOURCE = "topster.png"
OUTPUT = Path("stickers")

SIZE = 2500
GRID = 10
CELL = SIZE // GRID

# Leave a 15px gap between stickers.
# Each finished sticker will be 235 x 235px.
GAP = 15
STICKER = CELL - GAP

OUTPUT.mkdir(exist_ok=True)
(OUTPUT / "individual").mkdir(exist_ok=True)

image = Image.open(SOURCE).convert("RGB")

if image.size != (SIZE, SIZE):
    raise ValueError(f"Expected 2500x2500, got {image.size}")

# White sheet background
sheet = Image.new("RGB", (SIZE, SIZE), "white")

cutlines = []

for row in range(GRID):
    for col in range(GRID):

        index = row * GRID + col + 1

        # Crop original 250x250 cell
        left = col * CELL
        top = row * CELL

        sticker = image.crop((
            left, top,
            left + CELL, top + CELL
        ))

        # Save original individual image
        sticker.save(
            OUTPUT / "individual" / f"sticker_{index:03}.png"
        )

        # Scale to fit inside the gutter
        sticker = sticker.resize(
            (STICKER, STICKER),
            Image.Resampling.LANCZOS
        )

        # Center within original grid cell
        x = left + GAP // 2
        y = top + GAP // 2

        sheet.paste(sticker, (x, y))

        # Record cutline coordinates
        cutlines.append(
            (x, y, x + STICKER, y + STICKER)
        )

# Export design
sheet.save(OUTPUT / "design.png", dpi=(250, 250))

# Export vector cutlines
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg"',
    ' width="10in" height="10in"',
    ' viewBox="0 0 2500 2500">',
]

for x1, y1, x2, y2 in cutlines:
    svg.append(
        f'<rect x="{x1}" y="{y1}" '
        f'width="{x2-x1}" height="{y2-y1}" '
        f'fill="none" stroke="#ff00ff" stroke-width="2"/>'
    )

svg.append("</svg>")

(OUTPUT / "cutlines.svg").write_text(
    "\n".join(svg)
)

print("Finished! See the stickers/ folder.")