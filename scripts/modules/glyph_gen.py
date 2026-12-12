from core.file_utils import load_json
from PIL import Image

# Bedrock has no font providers like Java: custom characters come from glyph sheets.
# font/glyph_F0.png holds the characters U+F000 to U+F0FF, in a 16x16 grid. This turns every
# bitmap provider of Java's font/default.json into its cell on the right sheet.

SHEET_SIZE = 2048
GRID = 16
CELL_SIZE = SHEET_SIZE // GRID


def run(config, paths):
    print("--- Generating Bedrock glyphs ---")

    font_file = paths.java_exclusive / "assets" / "minecraft" / "font" / "default.json"
    if not font_file.exists():
        print("No custom Java font: nothing to do.\n")
        return

    sheets = {}  # sheet number (the code point's high byte) -> its image
    for provider in load_json(font_file)["providers"]:
        if provider["type"] != "bitmap":
            continue

        texture = _texture_path(paths, provider["file"])
        for char in "".join(provider["chars"]):
            code = ord(char)
            if code > 0xFFFF:
                raise ValueError(f"U+{code:X}: Bedrock glyph sheets only go up to U+FFFF")
            if not texture.exists():
                raise FileNotFoundError(f"U+{code:04X}: no texture at {texture}")

            sheet_number, position = divmod(code, 256)
            if sheet_number not in sheets:
                sheets[sheet_number] = Image.new("RGBA", (SHEET_SIZE, SHEET_SIZE))
            _paste(sheets[sheet_number], texture, position)

    output = paths.bedrock_dist / "font"
    output.mkdir(parents=True, exist_ok=True)
    for sheet_number, image in sheets.items():
        image.save(output / f"glyph_{sheet_number:02X}.png")

    print(f"Generated {len(sheets)} glyph sheets.\n")


def _texture_path(paths, file):
    """A Java font texture ("vaojincraft:ui/logo.png") -> the file in commons."""
    namespace, _, path = file.rpartition(":")
    return paths.commons / "assets" / (namespace or "minecraft") / "textures" / path


def _paste(sheet, texture, position):
    """Pastes the texture centred in its cell, shrunk if it's bigger than the cell."""
    with Image.open(texture) as source:
        sprite = source.convert("RGBA")
    if sprite.width > CELL_SIZE or sprite.height > CELL_SIZE:
        sprite.thumbnail((CELL_SIZE, CELL_SIZE), Image.Resampling.LANCZOS)

    row, column = divmod(position, GRID)
    x = column * CELL_SIZE + (CELL_SIZE - sprite.width) // 2
    y = row * CELL_SIZE + (CELL_SIZE - sprite.height) // 2
    sheet.paste(sprite, (x, y), sprite)
