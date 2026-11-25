"""
Generates all 9 UI & Portrait PNGs in public/assets/ui/:
- icon_interact_e.png (16x16)
- icon_alert_boss.png (16x16)
- icon_arrow_right.png (16x16)
- portrait_boss_neutral.png (64x64)
- portrait_boss_happy.png (64x64)
- portrait_boss_angry.png (64x64)
- portrait_budi.png (64x64)
- portrait_sri.png (64x64)
- portrait_kevin.png (64x64)
"""

from PIL import Image
from pixel_core import (
    PAL,
    add_auto_outline,
    boxed_rect,
    fill_rect,
    hline,
    new_canvas,
    px,
    save_asset,
    stroke_rect,
    vline,
)


# ==============================================================================
# 16x16 FLOATING UI ICONS
# ==============================================================================

def make_icon_interact_e() -> Image.Image:
    img = new_canvas(16, 16)
    # 3D keyboard keycap (x=1..14, y=1..14)
    fill_rect(img, 2, 14, 12, 2, PAL["SHADOW"])
    boxed_rect(img, 1, 1, 14, 14, PAL["YELLOW_DARK"])
    # Cut 4 outer corners for rounded keycap look
    for cx, cy in [(1, 1), (14, 1), (1, 14), (14, 14)]:
        px(img, cx, cy, PAL["TRANSPARENT"])
    for cx, cy in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        px(img, cx, cy, PAL["OUTLINE"])

    # Raised top face of keycap (x=3..12, y=2..11)
    fill_rect(img, 3, 2, 10, 9, PAL["YELLOW"])
    hline(img, 3, 12, 2, PAL["YELLOW_HI"])
    vline(img, 3, 2, 10, PAL["YELLOW_HI"])
    hline(img, 3, 12, 11, PAL["YELLOW_DARK"])

    # Crisp bold letter 'E' (x=5..10, y=4..9)
    vline(img, 5, 4, 9, PAL["OUTLINE"])
    vline(img, 6, 4, 9, PAL["OUTLINE"])
    hline(img, 5, 10, 4, PAL["OUTLINE"])
    hline(img, 5, 9, 6, PAL["OUTLINE"])
    hline(img, 5, 10, 9, PAL["OUTLINE"])
    return img


def make_icon_alert_boss() -> Image.Image:
    img = new_canvas(16, 16)
    bubble = new_canvas(16, 16)
    # Rounded red speech balloon
    fill_rect(bubble, 3, 2, 10, 9, PAL["RED"])
    fill_rect(bubble, 2, 3, 12, 7, PAL["RED"])
    hline(bubble, 4, 11, 2, PAL["RED_HI"])
    vline(bubble, 3, 3, 7, PAL["RED_HI"])
    hline(bubble, 3, 12, 10, PAL["RED_DARK"])
    # Pointer tail at bottom center
    hline(bubble, 6, 9, 11, PAL["RED_DARK"])
    hline(bubble, 7, 8, 12, PAL["RED_DARK"])
    px(bubble, 7, 13, PAL["RED_DARK"])

    # Bold white '!' exclamation mark
    fill_rect(bubble, 7, 3, 2, 4, PAL["SHIRT_WHITE"])
    fill_rect(bubble, 7, 8, 2, 2, PAL["SHIRT_WHITE"])

    outlined = add_auto_outline(bubble, PAL["OUTLINE"])
    img = Image.alpha_composite(img, outlined)
    return img


def make_icon_arrow_right() -> Image.Image:
    arrow = new_canvas(16, 16)
    # Arrow shaft (x=2..8, y=6..9)
    fill_rect(arrow, 2, 6, 7, 4, PAL["YELLOW"])
    hline(arrow, 2, 8, 6, PAL["YELLOW_HI"])
    hline(arrow, 2, 8, 9, PAL["YELLOW_DARK"])

    # Arrowhead pointing right (x=8..13, y=3..12)
    for step in range(6):
        x = 8 + step
        y0 = 3 + step
        y1 = 12 - step
        vline(arrow, x, y0, y1, PAL["YELLOW"])
        px(arrow, x, y0, PAL["YELLOW_HI"])
        px(arrow, x, y1, PAL["YELLOW_DARK"])
    # Red accent chevron inside shaft for extra visibility
    vline(arrow, 4, 6, 9, PAL["RED"])
    vline(arrow, 5, 7, 8, PAL["RED"])

    return add_auto_outline(arrow, PAL["OUTLINE"])


# ==============================================================================
# 64x64 EXPRESSIVE RPG PORTRAIT HELPERS
# ==============================================================================

def make_portrait_backdrop(bg_main, bg_stripe, border_accent) -> Image.Image:
    img = new_canvas(64, 64)
    fill_rect(img, 0, 0, 64, 64, bg_main)
    # Subtle diagonal / horizontal retro backdrop bands
    for y in range(4, 60, 8):
        hline(img, 2, 61, y, bg_stripe)
        hline(img, 2, 61, y + 1, bg_stripe)
    # Outer 2px RPG portrait frame
    stroke_rect(img, 0, 0, 64, 64, PAL["OUTLINE"])
    stroke_rect(img, 1, 1, 62, 62, border_accent)
    # Corner rivets
    for cx, cy in [(2, 2), (60, 2), (2, 60), (60, 60)]:
        fill_rect(img, cx, cy, 2, 2, PAL["OUTLINE"])
    return img


def compose_portrait(bg: Image.Image, fg: Image.Image) -> Image.Image:
    outlined_fg = add_auto_outline(fg, PAL["OUTLINE"])
    # Crop neatly inside 1px outer frame so frame border remains crisp
    out = bg.copy()
    inner = Image.alpha_composite(out.crop((1, 1, 63, 63)), outlined_fg.crop((1, 1, 63, 63)))
    out.paste(inner, (1, 1))
    stroke_rect(out, 0, 0, 64, 64, PAL["OUTLINE"])
    return out


def draw_rounded_head(fg: Image.Image, x0: int, y0: int, w: int, h: int, skin, skin_shade):
    fill_rect(fg, x0 + 3, y0, w - 6, h, skin)
    fill_rect(fg, x0 + 1, y0 + 2, w - 2, h - 4, skin)
    fill_rect(fg, x0, y0 + 4, w, h - 9, skin)
    # Chin & right-side shading (top-left lighting)
    hline(fg, x0 + 3, x0 + w - 4, y0 + h - 1, skin_shade)
    hline(fg, x0 + 2, x0 + w - 3, y0 + h - 2, skin_shade)
    vline(fg, x0 + w - 1, y0 + 5, y0 + h - 6, skin_shade)
    vline(fg, x0 + w - 2, y0 + 4, y0 + h - 4, skin_shade)


def make_boss_portrait(mood: str) -> Image.Image:
    """mood: 'neutral' | 'happy' | 'angry'"""
    if mood == "angry":
        bg = make_portrait_backdrop(PAL["MAROON_DARK"], PAL["MAROON"], PAL["RED"])
        # Dynamic fiery diagonal danger streaks in background
        for k in range(-20, 64, 10):
            for d in range(60):
                px(bg, k + d // 2, 2 + d, PAL["RED_DARK"])
    elif mood == "happy":
        bg = make_portrait_backdrop(PAL["SUIT_NAVY_DARK"], PAL["SUIT_NAVY"], PAL["GOLD"])
    else:
        bg = make_portrait_backdrop(PAL["TECH_DARK"], PAL["PANTS_SLATE"], PAL["WALL_GREY_HI"])

    fg = new_canvas(64, 64)
    skin = PAL["SKIN_MED"] if mood != "angry" else PAL["BLUSH"]
    skin_s = PAL["SKIN_MED_SHADE"] if mood != "angry" else PAL["RED"]

    # --- Suit Shoulders & Torso (y=44..62, x=10..53) ---
    fill_rect(fg, 12, 45, 40, 18, PAL["SUIT_NAVY"])
    fill_rect(fg, 10, 48, 44, 15, PAL["SUIT_NAVY"])
    fill_rect(fg, 12, 45, 16, 17, PAL["SUIT_NAVY_HI"])  # top-left lit shoulder
    fill_rect(fg, 38, 46, 14, 16, PAL["SUIT_NAVY_DARK"])

    # Neck + White Dress Shirt V-collar + Red Executive Tie
    fill_rect(fg, 26, 40, 12, 6, skin_s)
    for dy in range(0, 14):
        span = max(1, 7 - dy // 2)
        hline(fg, 32 - span, 31 + span, 44 + dy, PAL["SHIRT_WHITE"])
    # Suit lapels
    for dy in range(0, 14):
        vline(fg, 23 + dy // 2, 44 + dy, 46 + dy, PAL["OUTLINE"])
        vline(fg, 40 - dy // 2, 44 + dy, 46 + dy, PAL["OUTLINE"])
    # Red Tie
    fill_rect(fg, 30, 45, 4, 3, PAL["RED_DARK"])
    fill_rect(fg, 29, 48, 6, 13, PAL["RED"])
    vline(fg, 30, 48, 59, PAL["RED_HI"])
    # Gold lapel pin
    fill_rect(fg, 19, 51, 2, 2, PAL["GOLD_HI"])

    # --- Ears & Head (x=18..45, y=13..42 -> w=28, h=30) ---
    fill_rect(fg, 15, 25, 3, 7, skin)
    fill_rect(fg, 46, 25, 3, 7, skin_s)
    draw_rounded_head(fg, 18, 13, 28, 29, skin, skin_s)
    if mood == "angry":
        # Extra crimson flush across upper face & cheeks
        fill_rect(fg, 20, 20, 24, 11, PAL["RED_HI"])

    # --- Slicked-Back Silver Hair (y=9..23) ---
    fill_rect(fg, 20, 9, 24, 6, PAL["HAIR_SILVER"])
    fill_rect(fg, 17, 11, 30, 8, PAL["HAIR_SILVER"])
    hline(fg, 21, 41, 10, PAL["HAIR_SILVER_HI"])
    hline(fg, 19, 36, 12, PAL["HAIR_SILVER_HI"])
    hline(fg, 22, 44, 17, PAL["HAIR_SILVER_DARK"])
    # Sideburns
    fill_rect(fg, 17, 18, 3, 8, PAL["HAIR_SILVER_DARK"])
    fill_rect(fg, 44, 18, 3, 8, PAL["HAIR_SILVER_DARK"])

    # --- Glasses & Eyes (y=23..29) ---
    # Black rectangular executive frames
    stroke_rect(fg, 21, 24, 9, 6, PAL["OUTLINE"])
    stroke_rect(fg, 34, 24, 9, 6, PAL["OUTLINE"])
    hline(fg, 30, 33, 26, PAL["OUTLINE"])  # bridge
    hline(fg, 18, 20, 25, PAL["OUTLINE"])  # temple arms
    hline(fg, 43, 45, 25, PAL["OUTLINE"])

    if mood == "neutral":
        fill_rect(fg, 22, 25, 7, 4, PAL["SHIRT_WHITE"])
        fill_rect(fg, 35, 25, 7, 4, PAL["SHIRT_WHITE"])
        fill_rect(fg, 25, 26, 2, 3, PAL["OUTLINE"])
        fill_rect(fg, 38, 26, 2, 3, PAL["OUTLINE"])
        px(fg, 23, 25, PAL["SCREEN_CYAN_HI"])
        px(fg, 36, 25, PAL["SCREEN_CYAN_HI"])
        # Stern straight eyebrows
        hline(fg, 21, 29, 22, PAL["HAIR_SILVER_DARK"])
        hline(fg, 21, 29, 23, PAL["OUTLINE"])
        hline(fg, 34, 42, 22, PAL["HAIR_SILVER_DARK"])
        hline(fg, 34, 42, 23, PAL["OUTLINE"])
    elif mood == "happy":
        fill_rect(fg, 22, 25, 7, 4, PAL["SHIRT_WHITE"])
        fill_rect(fg, 35, 25, 7, 4, PAL["SHIRT_WHITE"])
        # Happy upward curved squinting eyes ^ ^
        hline(fg, 24, 27, 26, PAL["OUTLINE"])
        px(fg, 23, 27, PAL["OUTLINE"])
        px(fg, 28, 27, PAL["OUTLINE"])
        hline(fg, 37, 40, 26, PAL["OUTLINE"])
        px(fg, 36, 27, PAL["OUTLINE"])
        px(fg, 41, 27, PAL["OUTLINE"])
        # Raised pleased eyebrows
        hline(fg, 22, 28, 21, PAL["OUTLINE"])
        hline(fg, 35, 41, 21, PAL["OUTLINE"])
    elif mood == "angry":
        fill_rect(fg, 22, 25, 7, 4, PAL["YELLOW_HI"])
        fill_rect(fg, 35, 25, 7, 4, PAL["YELLOW_HI"])
        fill_rect(fg, 25, 26, 2, 2, PAL["OUTLINE"])
        fill_rect(fg, 37, 26, 2, 2, PAL["OUTLINE"])
        # Fierce V-slanted eyebrows
        for i in range(8):
            px(fg, 21 + i, 21 + i // 2, PAL["OUTLINE"])
            px(fg, 21 + i, 22 + i // 2, PAL["OUTLINE"])
            px(fg, 42 - i, 21 + i // 2, PAL["OUTLINE"])
            px(fg, 42 - i, 22 + i // 2, PAL["OUTLINE"])
        # Classic RPG forehead anger vein symbol (top-right of forehead)
        for vx, vy in [(39, 17), (41, 17), (38, 18), (42, 18), (38, 20), (42, 20), (39, 21), (41, 21)]:
            px(fg, vx, vy, PAL["OUTLINE"])
        px(fg, 40, 19, PAL["RED_HI"])

    # Nose
    vline(fg, 32, 28, 31, skin_s)
    px(fg, 31, 31, skin_s)

    # --- Silver Mustache & Mouth (y=33..39) ---
    fill_rect(fg, 25, 33, 14, 3, PAL["HAIR_SILVER"])
    hline(fg, 26, 37, 33, PAL["HAIR_SILVER_HI"])
    hline(fg, 24, 39, 35, PAL["HAIR_SILVER_DARK"])

    if mood == "neutral":
        hline(fg, 28, 35, 37, PAL["OUTLINE"])
    elif mood == "happy":
        # Big pleased grin showing white teeth
        fill_rect(fg, 26, 36, 12, 3, PAL["SHIRT_WHITE"])
        stroke_rect(fg, 25, 35, 14, 5, PAL["OUTLINE"])
        # Sparkle stars on background
        for sx, sy in [(9, 14), (54, 16), (8, 34), (55, 32)]:
            hline(bg, sx - 2, sx + 2, sy, PAL["GOLD_HI"])
            vline(bg, sx, sy - 2, sy + 2, PAL["GOLD_HI"])
            px(bg, sx, sy, PAL["SHIRT_WHITE"])
    elif mood == "angry":
        # Wide shouting mouth!
        stroke_rect(fg, 25, 35, 14, 6, PAL["OUTLINE"])
        fill_rect(fg, 26, 36, 12, 4, PAL["MAROON_DARK"])
        hline(fg, 26, 37, 36, PAL["SHIRT_WHITE"])  # upper teeth
        hline(fg, 28, 35, 39, PAL["RED_HI"])       # tongue

    return compose_portrait(bg, fg)


def make_portrait_budi() -> Image.Image:
    """Budi Santoso (45yo): Friendly naive employee, thin mustache, batik/polo shirt."""
    bg = make_portrait_backdrop(PAL["CARPET_DARK"], PAL["CARPET_LIGHT"], PAL["BLUE_HI"])
    fg = new_canvas(64, 64)

    skin = PAL["SKIN_MED"]
    skin_s = PAL["SKIN_MED_SHADE"]

    # Casual Warm Gold-Brown Batik / Polo Shirt (y=44..62)
    fill_rect(fg, 12, 45, 40, 18, PAL["BATIK_BROWN"])
    fill_rect(fg, 10, 48, 44, 15, PAL["BATIK_BROWN"])
    # Batik geometric diamond pattern across shirt
    for by in range(48, 61, 4):
        for bx in range(13, 51, 6):
            px(fg, bx, by, PAL["BATIK_GOLD"])
            px(fg, bx + 1, by + 1, PAL["GOLD_HI"])
            px(fg, bx - 1, by + 1, PAL["GOLD"])
            px(fg, bx, by + 2, PAL["BATIK_GOLD"])
    # Polo collar & placket
    fill_rect(fg, 26, 40, 12, 6, skin_s)
    fill_rect(fg, 23, 43, 6, 4, PAL["BATIK_GOLD"])
    fill_rect(fg, 35, 43, 6, 4, PAL["BATIK_GOLD"])
    fill_rect(fg, 30, 45, 4, 8, PAL["OAK_DARK"])
    px(fg, 31, 48, PAL["SHIRT_WHITE"])
    px(fg, 31, 51, PAL["SHIRT_WHITE"])

    # Ears & Head
    fill_rect(fg, 15, 25, 3, 7, skin)
    fill_rect(fg, 46, 25, 3, 7, skin_s)
    draw_rounded_head(fg, 18, 13, 28, 29, skin, skin_s)

    # Neat 45yo side-parted dark brown hair
    fill_rect(fg, 19, 10, 26, 7, PAL["HAIR_BROWN_DARK"])
    fill_rect(fg, 17, 12, 30, 7, PAL["HAIR_BROWN"])
    hline(fg, 21, 39, 11, PAL["HAIR_BROWN_HI"])
    # Side part notch on left forehead
    fill_rect(fg, 22, 17, 5, 2, skin)
    fill_rect(fg, 17, 18, 3, 7, PAL["HAIR_BROWN_DARK"])
    fill_rect(fg, 44, 18, 3, 7, PAL["HAIR_BROWN_DARK"])

    # Friendly arched eyebrows & hopeful wide eyes
    hline(fg, 22, 27, 22, PAL["HAIR_BROWN_DARK"])
    hline(fg, 36, 41, 22, PAL["HAIR_BROWN_DARK"])
    fill_rect(fg, 23, 25, 4, 4, PAL["OUTLINE"])
    fill_rect(fg, 37, 25, 4, 4, PAL["OUTLINE"])
    px(fg, 24, 25, PAL["SHIRT_WHITE"])
    px(fg, 38, 25, PAL["SHIRT_WHITE"])
    # Warm rosy cheeks
    fill_rect(fg, 20, 30, 3, 2, PAL["BLUSH"])
    fill_rect(fg, 41, 30, 3, 2, PAL["BLUSH"])

    # Nose + signature thin neat mustache + cheerful naive smile
    vline(fg, 32, 28, 31, skin_s)
    hline(fg, 26, 37, 34, PAL["HAIR_BROWN_DARK"])
    px(fg, 25, 35, PAL["HAIR_BROWN_DARK"])
    px(fg, 38, 35, PAL["HAIR_BROWN_DARK"])
    # Friendly open smile
    hline(fg, 28, 35, 36, PAL["OUTLINE"])
    hline(fg, 29, 34, 37, PAL["SHIRT_WHITE"])
    hline(fg, 29, 34, 38, PAL["OUTLINE"])

    return compose_portrait(bg, fg)


def make_portrait_sri() -> Image.Image:
    """Ibu Sri Wahyuni (52yo): Warm Indonesian housewife wearing neat teal hijab & reading glasses."""
    bg = make_portrait_backdrop(PAL["OAK_SHADOW"], PAL["OAK_TOP"], PAL["YELLOW"])
    fg = new_canvas(64, 64)

    skin = PAL["SKIN_LIGHT"]
    skin_s = PAL["SKIN_LIGHT_SHADE"]

    # Flowing Teal Hijab draping cleanly over shoulders & chest (y=10..62)
    fill_rect(fg, 11, 44, 42, 19, PAL["HIJAB_TEAL"])
    fill_rect(fg, 14, 13, 36, 34, PAL["HIJAB_TEAL"])
    fill_rect(fg, 18, 10, 28, 6, PAL["HIJAB_TEAL"])
    hline(fg, 20, 42, 11, PAL["HIJAB_TEAL_HI"])
    vline(fg, 15, 16, 48, PAL["HIJAB_TEAL_HI"])
    vline(fg, 48, 18, 56, PAL["HIJAB_TEAL_DARK"])
    # Hijab soft drape folds + gold floral brooch pin at chest
    hline(fg, 20, 43, 45, PAL["HIJAB_TEAL_DARK"])
    hline(fg, 22, 41, 49, PAL["HIJAB_TEAL_DARK"])
    fill_rect(fg, 30, 46, 4, 4, PAL["GOLD"])
    fill_rect(fg, 31, 47, 2, 2, PAL["GOLD_HI"])

    # Inner hijab underscarf + warm face oval (x=20..43, y=16..40)
    hline(fg, 22, 41, 16, PAL["SHIRT_WHITE"])
    hline(fg, 21, 42, 17, PAL["PLASTIC_MID"])
    draw_rounded_head(fg, 20, 17, 24, 24, skin, skin_s)

    # Gentle eyebrows
    hline(fg, 23, 27, 23, PAL["HAIR_BROWN"])
    hline(fg, 36, 40, 23, PAL["HAIR_BROWN"])

    # Thin gold-rimmed reading glasses + warm kind eyes
    stroke_rect(fg, 22, 25, 8, 5, PAL["GOLD_DARK"])
    stroke_rect(fg, 34, 25, 8, 5, PAL["GOLD_DARK"])
    hline(fg, 30, 33, 27, PAL["GOLD_DARK"])
    fill_rect(fg, 23, 26, 6, 3, PAL["SHIRT_WHITE"])
    fill_rect(fg, 35, 26, 6, 3, PAL["SHIRT_WHITE"])
    fill_rect(fg, 25, 26, 2, 3, PAL["OUTLINE"])
    fill_rect(fg, 37, 26, 2, 3, PAL["OUTLINE"])

    # Warm rosy cheeks + gentle motherly smile
    fill_rect(fg, 22, 31, 3, 2, PAL["BLUSH"])
    fill_rect(fg, 39, 31, 3, 2, PAL["BLUSH"])
    px(fg, 32, 30, skin_s)
    hline(fg, 28, 35, 35, PAL["MAROON_HI"])
    px(fg, 27, 34, PAL["MAROON_HI"])
    px(fg, 36, 34, PAL["MAROON_HI"])

    return compose_portrait(bg, fg)


def make_portrait_kevin() -> Image.Image:
    """Kevin Pratama (21yo): College gamer, messy dark hair, hoodie + gaming headset on neck."""
    bg = make_portrait_backdrop(PAL["SUIT_NAVY_DARK"], PAL["PANTS_SLATE_DARK"], PAL["SCREEN_CYAN"])
    fg = new_canvas(64, 64)

    skin = PAL["SKIN_LIGHT"]
    skin_s = PAL["SKIN_LIGHT_SHADE"]

    # Casual Slate-Purple Gamer Hoodie (y=45..62)
    fill_rect(fg, 12, 46, 40, 17, PAL["HOODIE_PURPLE"])
    fill_rect(fg, 10, 49, 44, 14, PAL["HOODIE_PURPLE"])
    fill_rect(fg, 12, 46, 15, 16, PAL["HOODIE_PURPLE_HI"])
    fill_rect(fg, 39, 47, 13, 15, PAL["HOODIE_PURPLE_DARK"])
    # Inner graphic tee + white hoodie drawstrings
    fill_rect(fg, 26, 40, 12, 7, skin_s)
    fill_rect(fg, 27, 46, 10, 5, PAL["TECH_DARK"])
    hline(fg, 29, 34, 48, PAL["SCREEN_CYAN"])
    vline(fg, 27, 49, 58, PAL["SHIRT_WHITE"])
    vline(fg, 36, 49, 58, PAL["SHIRT_WHITE"])

    # Chunky Gaming Headphones resting around neck (x=18..45, y=41..49)
    fill_rect(fg, 19, 41, 7, 8, PAL["TECH_DARK"])
    fill_rect(fg, 38, 41, 7, 8, PAL["TECH_DARK"])
    stroke_rect(fg, 20, 42, 5, 6, PAL["SCREEN_CYAN"])  # RGB cyan earcup ring!
    stroke_rect(fg, 39, 42, 5, 6, PAL["SCREEN_CYAN"])

    # Ears & Head
    fill_rect(fg, 16, 25, 3, 6, skin)
    fill_rect(fg, 45, 25, 3, 6, skin_s)
    draw_rounded_head(fg, 19, 14, 26, 27, skin, skin_s)

    # Trendy messy 21yo spiky bangs & dark hair
    fill_rect(fg, 19, 9, 26, 8, PAL["HAIR_CURLY"])
    fill_rect(fg, 17, 12, 30, 7, PAL["HAIR_CURLY"])
    # Spiky top tufts & shaggy bangs across forehead
    fill_rect(fg, 22, 7, 5, 2, PAL["HAIR_CURLY"])
    fill_rect(fg, 31, 7, 6, 2, PAL["HAIR_CURLY_HI"])
    hline(fg, 21, 40, 11, PAL["HAIR_CURLY_HI"])
    for bx, bh in [(20, 4), (25, 3), (30, 5), (36, 3), (40, 4)]:
        fill_rect(fg, bx, 18, 3, bh, PAL["HAIR_CURLY"])
    fill_rect(fg, 17, 18, 3, 7, PAL["HAIR_CURLY"])
    fill_rect(fg, 44, 18, 3, 7, PAL["HAIR_CURLY"])

    # Relaxed half-lidded gamer eyes & chill smirk
    hline(fg, 23, 27, 23, PAL["OUTLINE"])
    hline(fg, 36, 40, 23, PAL["OUTLINE"])
    fill_rect(fg, 24, 25, 4, 4, PAL["OUTLINE"])
    fill_rect(fg, 36, 25, 4, 4, PAL["OUTLINE"])
    px(fg, 25, 26, PAL["SHIRT_WHITE"])
    px(fg, 37, 26, PAL["SHIRT_WHITE"])

    vline(fg, 32, 28, 31, skin_s)
    # Casual confident half-smirk
    hline(fg, 28, 35, 35, PAL["OUTLINE"])
    px(fg, 36, 34, PAL["OUTLINE"])

    return compose_portrait(bg, fg)


def generate_ui_and_portraits():
    save_asset(make_icon_interact_e(), "ui/icon_interact_e.png")
    save_asset(make_icon_alert_boss(), "ui/icon_alert_boss.png")
    save_asset(make_icon_arrow_right(), "ui/icon_arrow_right.png")

    save_asset(make_boss_portrait("neutral"), "ui/portrait_boss_neutral.png")
    save_asset(make_boss_portrait("happy"), "ui/portrait_boss_happy.png")
    save_asset(make_boss_portrait("angry"), "ui/portrait_boss_angry.png")

    save_asset(make_portrait_budi(), "ui/portrait_budi.png")
    save_asset(make_portrait_sri(), "ui/portrait_sri.png")
    save_asset(make_portrait_kevin(), "ui/portrait_kevin.png")


if __name__ == "__main__":
    generate_ui_and_portraits()
    print("Generated all 9 UI icon and portrait assets successfully.")
