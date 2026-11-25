"""
Shared pixel-art palette and drawing helpers for Office Scam Simulator assets.
Strictly follows docs/DESIGN.md Master Color Palette and crisp 1px #28242c outlines.
"""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "public" / "assets"


def hex_rgba(hex_str: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


# --- Locked Master Palette from DESIGN.md + Harmonious Character Ramps ---
PAL = {
    "TRANSPARENT": (0, 0, 0, 0),
    "OUTLINE": hex_rgba("#28242c"),
    "SHADOW": hex_rgba("#3a3f4a", 115),
    "SHADOW_SOLID": hex_rgba("#3a3f4a"),

    # Architecture & Floors
    "WALL_GREY": hex_rgba("#7b7d85"),
    "WALL_GREY_HI": hex_rgba("#8e9099"),
    "WALL_GREY_DARK": hex_rgba("#63656d"),
    "NORTH_CREAM": hex_rgba("#d9d5cc"),
    "NORTH_CREAM_HI": hex_rgba("#e5e2da"),
    "NORTH_CREAM_SHADE": hex_rgba("#c7c2b8"),
    "NORTH_BASEBOARD": hex_rgba("#4c4e56"),
    "CARPET_LIGHT": hex_rgba("#677685"),
    "CARPET_MID": hex_rgba("#61707f"),
    "CARPET_DARK": hex_rgba("#5b6978"),
    "CARPET_HI": hex_rgba("#718191"),
    "WOOD_LIGHT": hex_rgba("#87593e"),
    "WOOD_MID": hex_rgba("#7b4f36"),
    "WOOD_DARK": hex_rgba("#6e452e"),
    "WOOD_HI": hex_rgba("#966649"),
    "HALL_LIGHT": hex_rgba("#cfd2d6"),
    "HALL_MID": hex_rgba("#c3c7cc"),
    "HALL_DARK": hex_rgba("#b2b7be"),

    # Furniture & Tech
    "OAK_TOP": hex_rgba("#a87e58"),
    "OAK_HI": hex_rgba("#ba8f68"),
    "OAK_GRAIN": hex_rgba("#966d49"),
    "OAK_SHADOW": hex_rgba("#7d5a3c"),
    "OAK_DARK": hex_rgba("#61442b"),
    "MAHOGANY": hex_rgba("#5e3326"),
    "MAHOGANY_HI": hex_rgba("#754233"),
    "MAHOGANY_DARK": hex_rgba("#452319"),
    "TECH_DARK": hex_rgba("#3b3f47"),
    "TECH_MID": hex_rgba("#4b505a"),
    "TECH_HI": hex_rgba("#5c626e"),
    "PLASTIC_WHITE": hex_rgba("#e2e5ea"),
    "PLASTIC_MID": hex_rgba("#c8cdd6"),
    "PLASTIC_DARK": hex_rgba("#9fa6b2"),

    # Accents & Status
    "BLUE": hex_rgba("#5998c5"),
    "BLUE_HI": hex_rgba("#88c0e8"),
    "BLUE_DARK": hex_rgba("#3d7096"),
    "SCREEN_CYAN": hex_rgba("#5fd4e8"),
    "SCREEN_CYAN_HI": hex_rgba("#aef0fa"),
    "RED": hex_rgba("#c43e3e"),
    "RED_HI": hex_rgba("#e36b6b"),
    "RED_DARK": hex_rgba("#8c2727"),
    "GREEN": hex_rgba("#3d7033"),
    "GREEN_HI": hex_rgba("#58964b"),
    "GREEN_DARK": hex_rgba("#294f22"),
    "SAFE_GREEN": hex_rgba("#4d5e44"),
    "SAFE_HI": hex_rgba("#647859"),
    "SAFE_DARK": hex_rgba("#374430"),
    "YELLOW": hex_rgba("#f2d661"),
    "YELLOW_HI": hex_rgba("#fff09e"),
    "YELLOW_DARK": hex_rgba("#cca835"),
    "GOLD": hex_rgba("#d9a441"),
    "GOLD_HI": hex_rgba("#f2cb6d"),
    "GOLD_DARK": hex_rgba("#9e7122"),
    "MAROON": hex_rgba("#7d2633"),
    "MAROON_HI": hex_rgba("#9c3544"),
    "MAROON_DARK": hex_rgba("#571822"),
    "PINK_NOTE": hex_rgba("#e88ca5"),
    "CORK": hex_rgba("#9c7147"),
    "CORK_DARK": hex_rgba("#7d5834"),

    # Character Skin, Hair & Clothes
    "SKIN_LIGHT": hex_rgba("#f2c29b"),
    "SKIN_LIGHT_SHADE": hex_rgba("#dfa77e"),
    "SKIN_MED": hex_rgba("#e3ae88"),
    "SKIN_MED_SHADE": hex_rgba("#c9926d"),
    "SKIN_TAN": hex_rgba("#b57850"),
    "SKIN_TAN_SHADE": hex_rgba("#965f3c"),
    "BLUSH": hex_rgba("#e3867d"),

    "HAIR_BROWN": hex_rgba("#6b442b"),
    "HAIR_BROWN_HI": hex_rgba("#855739"),
    "HAIR_BROWN_DARK": hex_rgba("#4f301d"),
    "HAIR_CHESTNUT": hex_rgba("#7d482a"),
    "HAIR_CHESTNUT_HI": hex_rgba("#995c38"),
    "HAIR_CHESTNUT_DARK": hex_rgba("#5c331c"),
    "HAIR_CURLY": hex_rgba("#33292a"),
    "HAIR_CURLY_HI": hex_rgba("#4a3d3f"),
    "HAIR_SILVER": hex_rgba("#b8bcc4"),
    "HAIR_SILVER_HI": hex_rgba("#d5d9e0"),
    "HAIR_SILVER_DARK": hex_rgba("#8e939e"),

    "SHIRT_WHITE": hex_rgba("#ebedf2"),
    "SHIRT_SHADE": hex_rgba("#cfd4de"),
    "SUIT_NAVY": hex_rgba("#2b3856"),
    "SUIT_NAVY_HI": hex_rgba("#394a70"),
    "SUIT_NAVY_DARK": hex_rgba("#1e273d"),
    "BLOUSE_SKY": hex_rgba("#73aee0"),
    "BLOUSE_SKY_SHADE": hex_rgba("#568ec2"),
    "HOODIE_GREEN": hex_rgba("#43945b"),
    "HOODIE_GREEN_SHADE": hex_rgba("#317344"),
    "JEANS_BLUE": hex_rgba("#3b669c"),
    "JEANS_SHADE": hex_rgba("#2b4d78"),
    "PANTS_SLATE": hex_rgba("#434854"),
    "PANTS_SLATE_DARK": hex_rgba("#323640"),
    "SHOE_BROWN": hex_rgba("#4a3228"),
    "SHOE_DARK": hex_rgba("#2c2a33"),
    "BATIK_GOLD": hex_rgba("#c98a3c"),
    "BATIK_BROWN": hex_rgba("#6e4226"),
    "HIJAB_TEAL": hex_rgba("#4a8c87"),
    "HIJAB_TEAL_HI": hex_rgba("#64aba5"),
    "HIJAB_TEAL_DARK": hex_rgba("#346965"),
    "HOODIE_PURPLE": hex_rgba("#52588a"),
    "HOODIE_PURPLE_HI": hex_rgba("#6b72ab"),
    "HOODIE_PURPLE_DARK": hex_rgba("#3a3f66"),
}


def new_canvas(w: int, h: int, bg=(0, 0, 0, 0)) -> Image.Image:
    return Image.new("RGBA", (w, h), bg)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]):
    if 0 <= x < img.width and 0 <= y < img.height:
        if color[3] == 255 or img.getpixel((x, y))[3] == 0:
            img.putpixel((x, y), color)
        elif color[3] > 0:
            # Alpha composite over existing pixel
            dst = img.getpixel((x, y))
            sa = color[3] / 255.0
            da = dst[3] / 255.0
            out_a = sa + da * (1.0 - sa)
            if out_a > 0:
                r = int((color[0] * sa + dst[0] * da * (1.0 - sa)) / out_a)
                g = int((color[1] * sa + dst[1] * da * (1.0 - sa)) / out_a)
                b = int((color[2] * sa + dst[2] * da * (1.0 - sa)) / out_a)
                img.putpixel((x, y), (r, g, b, int(out_a * 255)))


def fill_rect(img: Image.Image, x0: int, y0: int, w: int, h: int, color):
    for yy in range(y0, y0 + h):
        for xx in range(x0, x0 + w):
            px(img, xx, yy, color)


def stroke_rect(img: Image.Image, x0: int, y0: int, w: int, h: int, color):
    for xx in range(x0, x0 + w):
        px(img, xx, y0, color)
        px(img, xx, y0 + h - 1, color)
    for yy in range(y0, y0 + h):
        px(img, x0, yy, color)
        px(img, x0 + w - 1, yy, color)


def boxed_rect(img: Image.Image, x0: int, y0: int, w: int, h: int, fill, outline=None):
    if outline is None:
        outline = PAL["OUTLINE"]
    fill_rect(img, x0 + 1, y0 + 1, max(0, w - 2), max(0, h - 2), fill)
    stroke_rect(img, x0, y0, w, h, outline)


def hline(img: Image.Image, x0: int, x1: int, y: int, color):
    for xx in range(min(x0, x1), max(x0, x1) + 1):
        px(img, xx, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color):
    for yy in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, yy, color)


def add_auto_outline(img: Image.Image, outline_color=None) -> Image.Image:
    """Adds a crisp 1px 4-connected outline around opaque pixels where transparent."""
    if outline_color is None:
        outline_color = PAL["OUTLINE"]
    out = img.copy()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        if img.getpixel((nx, ny))[3] == 255:
                            out.putpixel((x, y), outline_color)
                            break
    return out


def save_asset(img: Image.Image, rel_path: str):
    target = ASSETS_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    img.save(target, format="PNG")
    return target
