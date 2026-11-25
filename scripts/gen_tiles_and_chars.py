"""
Generates:
1. public/assets/tilesets/office_tileset.png (128x128 px, 8x8 grid of 16x16 tiles)
2. public/assets/sprites/char_player.png (64x128 px, 4x4 grid of 16x32 frames)
3. public/assets/sprites/char_boss.png (64x128 px)
4. public/assets/sprites/char_coworker_f.png (64x128 px)
5. public/assets/sprites/char_coworker_m.png (64x128 px)
"""

from PIL import Image
from pixel_core import (
    PAL,
    add_auto_outline,
    fill_rect,
    hline,
    new_canvas,
    px,
    save_asset,
    vline,
)


def make_tile(fn) -> Image.Image:
    t = new_canvas(16, 16)
    fn(t)
    return t


def build_office_tileset() -> Image.Image:
    sheet = new_canvas(128, 128)

    def put_tile(col: int, row: int, tile: Image.Image):
        sheet.paste(tile, (col * 16, row * 16))

    # --- Helper floor builders ---
    def draw_carpet(t: Image.Image, variant: int = 0, top_shadow: bool = False):
        fill_rect(t, 0, 0, 16, 16, PAL["CARPET_LIGHT"])
        # Subtle vertical carpet weave like references/office.png
        for x in range(0, 15, 2):
            offset = (x + variant * 3) % 4
            for y in range(0, 15):
                if (y + offset) % 4 == 0:
                    px(t, x, y, PAL["CARPET_HI"])
                elif (y + offset) % 4 == 2:
                    px(t, x, y, PAL["CARPET_MID"])
        # Tile grid border at right & bottom
        hline(t, 0, 15, 15, PAL["CARPET_DARK"])
        vline(t, 15, 0, 15, PAL["CARPET_DARK"])
        hline(t, 1, 14, 0, PAL["CARPET_HI"])
        if top_shadow:
            fill_rect(t, 0, 0, 16, 2, PAL["CARPET_DARK"])
            hline(t, 0, 15, 2, PAL["CARPET_MID"])

    def draw_wood(t: Image.Image, variant: int = 0, top_shadow: bool = False):
        fill_rect(t, 0, 0, 16, 16, PAL["WOOD_LIGHT"])
        # 4 horizontal parquet planks (4px tall each)
        joints = [(6, 14, 3, 11), (10, 2, 13, 5)][variant % 2]
        for p_idx in range(4):
            y0 = p_idx * 4
            hline(t, 0, 15, y0, PAL["WOOD_HI"])
            hline(t, 0, 15, y0 + 2, PAL["WOOD_MID"])
            hline(t, 0, 15, y0 + 3, PAL["WOOD_DARK"])
            jx = joints[p_idx]
            vline(t, jx, y0, y0 + 3, PAL["WOOD_DARK"])
            px(t, (jx + 1) % 16, y0 + 1, PAL["WOOD_HI"])
        if top_shadow:
            fill_rect(t, 0, 0, 16, 2, PAL["WOOD_DARK"])

    def draw_hall_tile(t: Image.Image, left_shadow: bool = False):
        fill_rect(t, 0, 0, 16, 16, PAL["HALL_LIGHT"])
        hline(t, 0, 14, 0, PAL["PLASTIC_WHITE"])
        vline(t, 0, 0, 14, PAL["PLASTIC_WHITE"])
        hline(t, 0, 15, 15, PAL["HALL_DARK"])
        vline(t, 15, 0, 15, PAL["HALL_DARK"])
        hline(t, 1, 14, 14, PAL["HALL_MID"])
        if left_shadow:
            vline(t, 0, 0, 15, PAL["HALL_DARK"])
            vline(t, 1, 0, 15, PAL["HALL_MID"])

    # Row 0: Floors (0..7)
    put_tile(0, 0, make_tile(lambda t: draw_carpet(t, 0, False)))
    put_tile(1, 0, make_tile(lambda t: draw_carpet(t, 1, False)))
    put_tile(2, 0, make_tile(lambda t: draw_carpet(t, 0, True)))
    put_tile(3, 0, make_tile(lambda t: draw_wood(t, 0, False)))
    put_tile(4, 0, make_tile(lambda t: draw_wood(t, 1, False)))
    put_tile(5, 0, make_tile(lambda t: draw_wood(t, 0, True)))
    put_tile(6, 0, make_tile(lambda t: draw_hall_tile(t, False)))
    # Threshold tile (carpet left -> wood right)
    def draw_threshold(t: Image.Image):
        draw_carpet(t, 0, False)
        for y in range(16):
            for x in range(9, 16):
                px(t, x, y, PAL["WOOD_LIGHT"] if y % 4 < 2 else PAL["WOOD_MID"])
            if y % 4 == 3:
                hline(t, 9, 15, y, PAL["WOOD_DARK"])
        fill_rect(t, 6, 0, 4, 16, PAL["OAK_SHADOW"])
        vline(t, 6, 0, 15, PAL["OUTLINE"])
        vline(t, 7, 0, 15, PAL["OAK_TOP"])
        vline(t, 9, 0, 15, PAL["OUTLINE"])

    put_tile(7, 0, make_tile(draw_threshold))

    # Row 1: North Wall Upper (8..15)
    def draw_north_top(t: Image.Image, left_shade: bool = False, boss_style: bool = False):
        fill_rect(t, 0, 0, 16, 16, PAL["NORTH_CREAM"])
        hline(t, 0, 15, 0, PAL["NORTH_CREAM_SHADE"])
        hline(t, 0, 15, 1, PAL["NORTH_CREAM_HI"])
        if boss_style:
            hline(t, 0, 15, 2, PAL["OAK_TOP"])
            hline(t, 0, 15, 3, PAL["NORTH_CREAM_SHADE"])
        if left_shade:
            vline(t, 0, 0, 15, PAL["NORTH_CREAM_SHADE"])
            vline(t, 1, 0, 15, PAL["NORTH_CREAM"])

    put_tile(0, 1, make_tile(lambda t: draw_north_top(t, False, False)))
    put_tile(1, 1, make_tile(lambda t: draw_north_top(t, True, False)))
    put_tile(2, 1, make_tile(lambda t: draw_north_top(t, False, True)))
    put_tile(3, 1, make_tile(lambda t: draw_north_top(t, True, True)))

    # Row 2: North Wall Lower + Baseboard (16..23)
    def draw_north_bottom(
        t: Image.Image, left_shade: bool = False, outlet: bool = False, boss_style: bool = False
    ):
        fill_rect(t, 0, 0, 16, 16, PAL["NORTH_CREAM"])
        hline(t, 0, 15, 11, PAL["NORTH_CREAM_SHADE"])
        if boss_style:
            # Rich mahogany wainscoting trim on lower wall
            fill_rect(t, 0, 9, 16, 6, PAL["MAHOGANY"])
            hline(t, 0, 15, 9, PAL["MAHOGANY_HI"])
            stroke_inner = PAL["MAHOGANY_DARK"]
            for x in (2, 13):
                vline(t, x, 10, 13, stroke_inner)
            hline(t, 0, 15, 14, PAL["MAHOGANY_DARK"])
            hline(t, 0, 15, 15, PAL["OUTLINE"])
        else:
            fill_rect(t, 0, 12, 16, 3, PAL["NORTH_BASEBOARD"])
            hline(t, 0, 15, 12, PAL["TECH_HI"])
            hline(t, 0, 15, 15, PAL["OUTLINE"])
            if outlet:
                fill_rect(t, 6, 7, 4, 3, PAL["PLASTIC_WHITE"])
                hline(t, 6, 9, 6, PAL["PLASTIC_DARK"])
                px(t, 7, 8, PAL["OUTLINE"])
                px(t, 8, 8, PAL["OUTLINE"])
        if left_shade:
            vline(t, 0, 0, 11, PAL["NORTH_CREAM_SHADE"])

    put_tile(0, 2, make_tile(lambda t: draw_north_bottom(t, False, False, False)))
    put_tile(1, 2, make_tile(lambda t: draw_north_bottom(t, False, True, False)))
    put_tile(2, 2, make_tile(lambda t: draw_north_bottom(t, True, False, False)))
    put_tile(3, 2, make_tile(lambda t: draw_north_bottom(t, False, False, True)))
    put_tile(4, 2, make_tile(lambda t: draw_north_bottom(t, True, False, True)))

    # Row 3 & Row 4: Outer & Divider Grey Cutaway Walls (#7b7d85 with crisp #28242c borders)
    def wall_base(t: Image.Image, edges: str = ""):
        fill_rect(t, 0, 0, 16, 16, PAL["WALL_GREY"])
        if "T" in edges:
            hline(t, 0, 15, 0, PAL["OUTLINE"])
            hline(t, 0, 15, 1, PAL["WALL_GREY_HI"])
        if "B" in edges:
            hline(t, 0, 15, 15, PAL["OUTLINE"])
            hline(t, 0, 15, 14, PAL["WALL_GREY_DARK"])
        if "L" in edges:
            vline(t, 0, 0, 15, PAL["OUTLINE"])
            vline(t, 1, 0, 15, PAL["WALL_GREY_HI"])
        if "R" in edges:
            vline(t, 15, 0, 15, PAL["OUTLINE"])
            vline(t, 14, 0, 15, PAL["WALL_GREY_DARK"])

    # 24: Solid wall fill
    put_tile(0, 3, make_tile(lambda t: wall_base(t, "")))
    # 25: Top horizontal wall (T+B)
    put_tile(1, 3, make_tile(lambda t: wall_base(t, "TB")))
    # 26: Bottom horizontal wall (T+B)
    put_tile(2, 3, make_tile(lambda t: wall_base(t, "TB")))
    # 27: Left vertical wall (L+R)
    put_tile(3, 3, make_tile(lambda t: wall_base(t, "LR")))
    # 28: Right vertical wall (L+R)
    put_tile(4, 3, make_tile(lambda t: wall_base(t, "LR")))
    # 29: Divider vertical wall (L+R)
    put_tile(5, 3, make_tile(lambda t: wall_base(t, "LR")))

    # Corners (clean inner L-turn without crossing lines inside the grey wall!)
    def corner_tl(t: Image.Image):
        fill_rect(t, 0, 0, 16, 16, PAL["WALL_GREY"])
        hline(t, 0, 15, 0, PAL["OUTLINE"])
        vline(t, 0, 0, 15, PAL["OUTLINE"])
        hline(t, 1, 15, 1, PAL["WALL_GREY_HI"])
        vline(t, 1, 1, 15, PAL["WALL_GREY_HI"])
        px(t, 15, 15, PAL["OUTLINE"])

    def corner_tr(t: Image.Image):
        fill_rect(t, 0, 0, 16, 16, PAL["WALL_GREY"])
        hline(t, 0, 15, 0, PAL["OUTLINE"])
        vline(t, 15, 0, 15, PAL["OUTLINE"])
        hline(t, 0, 14, 1, PAL["WALL_GREY_HI"])
        vline(t, 14, 1, 15, PAL["WALL_GREY_DARK"])
        px(t, 0, 15, PAL["OUTLINE"])

    def corner_bl(t: Image.Image):
        fill_rect(t, 0, 0, 16, 16, PAL["WALL_GREY"])
        hline(t, 0, 15, 15, PAL["OUTLINE"])
        vline(t, 0, 0, 15, PAL["OUTLINE"])
        vline(t, 1, 0, 14, PAL["WALL_GREY_HI"])
        hline(t, 1, 15, 14, PAL["WALL_GREY_DARK"])
        px(t, 15, 0, PAL["OUTLINE"])

    def corner_br(t: Image.Image):
        fill_rect(t, 0, 0, 16, 16, PAL["WALL_GREY"])
        hline(t, 0, 15, 15, PAL["OUTLINE"])
        vline(t, 15, 0, 15, PAL["OUTLINE"])
        vline(t, 14, 0, 14, PAL["WALL_GREY_DARK"])
        hline(t, 0, 14, 14, PAL["WALL_GREY_DARK"])
        px(t, 0, 0, PAL["OUTLINE"])

    put_tile(6, 3, make_tile(corner_tl))  # 30
    put_tile(7, 3, make_tile(corner_tr))  # 31
    put_tile(0, 4, make_tile(corner_bl))  # 32
    put_tile(1, 4, make_tile(corner_br))  # 33

    # T-junctions for Divider column 14
    def tjunc_top(t: Image.Image):
        fill_rect(t, 0, 0, 16, 16, PAL["WALL_GREY"])
        hline(t, 0, 15, 0, PAL["OUTLINE"])
        hline(t, 0, 15, 1, PAL["WALL_GREY_HI"])
        px(t, 0, 15, PAL["OUTLINE"])
        px(t, 15, 15, PAL["OUTLINE"])

    def tjunc_bottom(t: Image.Image):
        fill_rect(t, 0, 0, 16, 16, PAL["WALL_GREY"])
        hline(t, 0, 15, 15, PAL["OUTLINE"])
        hline(t, 0, 15, 14, PAL["WALL_GREY_DARK"])
        px(t, 0, 0, PAL["OUTLINE"])
        px(t, 15, 0, PAL["OUTLINE"])

    put_tile(2, 4, make_tile(tjunc_top))     # 34
    put_tile(3, 4, make_tile(tjunc_bottom))  # 35

    # Doorway wall end-caps
    put_tile(4, 4, make_tile(lambda t: wall_base(t, "LRB")))  # 36: Divider cap above Boss door
    put_tile(5, 4, make_tile(lambda t: wall_base(t, "LRT")))  # 37: Divider cap below Boss door
    put_tile(6, 4, make_tile(lambda t: wall_base(t, "TBR")))  # 38: Bottom wall cap left of Entrance
    put_tile(7, 4, make_tile(lambda t: wall_base(t, "TBL")))  # 39: Bottom wall cap right of Entrance

    # Row 5: Doorway Floor Transitions
    def boss_door_top(t: Image.Image):
        draw_threshold(t)
        # Subtle shadow cast from top doorframe cap
        fill_rect(t, 0, 0, 16, 2, PAL["SHADOW"])

    put_tile(0, 5, make_tile(boss_door_top))                  # 40
    put_tile(1, 5, make_tile(draw_threshold))                 # 41
    put_tile(2, 5, make_tile(lambda t: draw_hall_tile(t, True)))   # 42
    put_tile(3, 5, make_tile(lambda t: draw_hall_tile(t, False)))  # 43

    return sheet


# ==============================================================================
# CHARACTER SPRITESHEET GENERATOR (64x128 px = 4 cols x 4 rows of 16x32 px)
# Row 0: Down | Row 1: Left | Row 2: Right | Row 3: Up
# Col 0: Idle | Col 1: Step A | Col 2: Idle | Col 3: Step B
# ==============================================================================

def draw_character_frame(spec: dict, direction: str, step: int) -> Image.Image:
    """
    step: 0 = idle, 1 = walk_left_foot, 2 = idle, 3 = walk_right_foot
    Draws interior pixels cleanly, then applies 1px #28242c outline + ground shadow!
    """
    body = new_canvas(16, 32)
    bob = 1 if step in (1, 3) else 0

    skin = spec["skin"]
    skin_s = spec["skin_shade"]
    hair = spec["hair"]
    hair_hi = spec["hair_hi"]
    hair_d = spec["hair_dark"]
    top_c = spec["top"]
    top_s = spec["top_shade"]
    bot_c = spec["bottom"]
    bot_s = spec["bottom_shade"]
    shoe_c = spec["shoe"]
    style = spec["style"]  # "player" | "boss" | "lady" | "dev"

    hy = 5 + bob  # Head top Y (interior starts at hy)

    if direction in ("down", "up"):
        # --- HEAD BASE (x: 3..12 = 10px interior -> 12px with outline) ---
        fill_rect(body, 4, hy, 8, 1, hair)
        fill_rect(body, 3, hy + 1, 10, 10, skin if direction == "down" else hair)
        fill_rect(body, 4, hy + 11, 8, 1, skin_s if direction == "down" else hair_d)

        if direction == "down":
            # Hair top & sideburns
            fill_rect(body, 3, hy + 1, 10, 4, hair)
            hline(body, 5, 10, hy + 1, hair_hi)

            if style == "player":
                # Cute bangs notches like reference Office Worker
                px(body, 6, hy + 4, skin)
                px(body, 9, hy + 4, skin)
                vline(body, 3, hy + 4, hy + 6, hair_d)
                vline(body, 12, hy + 4, hy + 6, hair_d)
            elif style == "lady":
                # Long side hair locks framing face down to shoulders
                vline(body, 2, hy + 3, hy + 13, hair)
                vline(body, 3, hy + 4, hy + 12, hair_d)
                vline(body, 13, hy + 3, hy + 13, hair)
                vline(body, 12, hy + 4, hy + 12, hair_d)
                px(body, 7, hy + 4, skin)
            elif style == "dev":
                # Fluffy curly top tufts + red headset earcups
                px(body, 4, hy - 1, hair)
                px(body, 7, hy - 1, hair_hi)
                px(body, 10, hy - 1, hair)
                fill_rect(body, 3, hy + 1, 10, 4, hair)
                px(body, 5, hy + 2, hair_hi)
                px(body, 9, hy + 2, hair_hi)
                # Red headphones on ears
                vline(body, 2, hy + 6, hy + 9, PAL["RED"])
                vline(body, 13, hy + 6, hy + 9, PAL["RED"])
            elif style == "boss":
                # Silver neat hair, stern eyebrows, glasses, silver mustache
                fill_rect(body, 3, hy + 1, 10, 3, hair)
                hline(body, 5, 10, hy + 1, hair_hi)
                vline(body, 3, hy + 3, hy + 6, hair_d)
                vline(body, 12, hy + 3, hy + 6, hair_d)

            # Eyes & Blush
            if style == "boss":
                # Stern eyebrows + glasses frames
                hline(body, 4, 6, hy + 5, PAL["OUTLINE"])
                hline(body, 9, 11, hy + 5, PAL["OUTLINE"])
                # Glasses lenses + bridge
                hline(body, 4, 11, hy + 6, PAL["OUTLINE"])
                px(body, 5, hy + 6, PAL["PLASTIC_WHITE"])
                px(body, 10, hy + 6, PAL["PLASTIC_WHITE"])
                px(body, 6, hy + 7, PAL["OUTLINE"])
                px(body, 9, hy + 7, PAL["OUTLINE"])
                px(body, 5, hy + 7, PAL["PLASTIC_WHITE"])
                px(body, 10, hy + 7, PAL["PLASTIC_WHITE"])
                # Silver mustache
                hline(body, 6, 9, hy + 9, hair_d)
            else:
                # 1x2 vertical eyes at x=5 and x=10
                vline(body, 5, hy + 6, hy + 7, PAL["OUTLINE"])
                vline(body, 10, hy + 6, hy + 7, PAL["OUTLINE"])
                # Cheek blush
                px(body, 4, hy + 8, PAL["BLUSH"])
                px(body, 11, hy + 8, PAL["BLUSH"])

        else:
            # --- FACING UP (Back of head) ---
            fill_rect(body, 4, hy, 8, 1, hair_hi)
            fill_rect(body, 3, hy + 1, 10, 10, hair)
            hline(body, 4, 11, hy + 2, hair_hi)
            hline(body, 3, 12, hy + 10, hair_d)
            fill_rect(body, 4, hy + 11, 8, 1, hair_d)
            if style == "lady":
                fill_rect(body, 2, hy + 3, 12, 11, hair)
                hline(body, 4, 11, hy + 3, hair_hi)
                hline(body, 3, 12, hy + 13, hair_d)
            elif style == "dev":
                px(body, 4, hy - 1, hair)
                px(body, 7, hy - 1, hair_hi)
                px(body, 10, hy - 1, hair)
                vline(body, 2, hy + 6, hy + 9, PAL["RED"])
                vline(body, 13, hy + 6, hy + 9, PAL["RED"])

        # --- TORSO & ARMS (y: 17+bob .. 23+bob) ---
        ty = 17 + bob
        fill_rect(body, 5, ty, 6, 6, top_c)
        hline(body, 5, 10, ty + 5, top_s)

        if direction == "down":
            if style == "player":
                # Blue tie down center
                vline(body, 7, ty, ty + 4, PAL["BLUE"])
                px(body, 8, ty, PAL["BLUE_DARK"])
            elif style == "boss":
                # Suit lapels + white shirt V + red tie
                px(body, 7, ty, PAL["SHIRT_WHITE"])
                px(body, 8, ty, PAL["SHIRT_WHITE"])
                vline(body, 7, ty + 1, ty + 4, PAL["RED"])
                vline(body, 6, ty, ty + 3, PAL["SUIT_NAVY_DARK"])
                vline(body, 9, ty, ty + 3, PAL["SUIT_NAVY_DARK"])
            elif style == "lady":
                # Collar highlight
                px(body, 6, ty, PAL["SHIRT_WHITE"])
                px(body, 9, ty, PAL["SHIRT_WHITE"])
            elif style == "dev":
                # White hoodie drawstrings
                vline(body, 6, ty + 1, ty + 3, PAL["SHIRT_WHITE"])
                vline(body, 9, ty + 1, ty + 3, PAL["SHIRT_WHITE"])

        # Arms (left x=3..4, right x=11..12) with walk swing
        l_arm_y = ty + (1 if step == 1 else (-1 if step == 3 else 0))
        r_arm_y = ty + (-1 if step == 1 else (1 if step == 3 else 0))
        fill_rect(body, 3, l_arm_y, 2, 4, top_s if direction == "up" else top_c)
        fill_rect(body, 3, l_arm_y + 4, 2, 1, skin)
        fill_rect(body, 11, r_arm_y, 2, 4, top_s)
        fill_rect(body, 11, r_arm_y + 4, 2, 1, skin_s)

        # --- LEGS & SHOES (y: 23+bob .. 29) ---
        ly = 23 + bob
        if style == "lady":
            # Navy skirt + legs + maroon shoes
            fill_rect(body, 4, ly, 8, 3, bot_c)
            hline(body, 4, 11, ly + 2, bot_s)
            l_foot_end = 28 if step == 1 else 29
            r_foot_end = 28 if step == 3 else 29
            vline(body, 5, ly + 3, l_foot_end - 1, skin)
            vline(body, 6, ly + 3, l_foot_end - 1, skin_s)
            vline(body, 9, ly + 3, r_foot_end - 1, skin)
            vline(body, 10, ly + 3, r_foot_end - 1, skin_s)
            hline(body, 5, 6, l_foot_end, shoe_c)
            hline(body, 9, 10, r_foot_end, shoe_c)
        else:
            # Pants waist + two legs with center gap at bottom
            fill_rect(body, 5, ly, 6, 2, bot_c)
            l_foot_end = 28 if step == 1 else 29
            r_foot_end = 28 if step == 3 else 29
            for yy in range(ly + 2, l_foot_end):
                px(body, 5, yy, bot_c)
                px(body, 6, yy, bot_s)
            for yy in range(ly + 2, r_foot_end):
                px(body, 9, yy, bot_c)
                px(body, 10, yy, bot_s)
            hline(body, 5, 6, l_foot_end, shoe_c)
            hline(body, 9, 10, r_foot_end, shoe_c)

    else:
        # --- SIDE PROFILE (LEFT or RIGHT) ---
        # Build facing LEFT first, then flip horizontally if RIGHT!
        fill_rect(body, 5, hy, 7, 1, hair)
        fill_rect(body, 4, hy + 1, 9, 10, skin)
        fill_rect(body, 5, hy + 11, 7, 1, skin_s)
        # Cute 1px nose poking left
        px(body, 3, hy + 7, skin)

        # Hair cap & back of head
        fill_rect(body, 4, hy + 1, 9, 3, hair)
        hline(body, 5, 11, hy + 1, hair_hi)
        fill_rect(body, 9, hy + 4, 4, 6, hair)
        vline(body, 12, hy + 3, hy + 9, hair_d)
        px(body, 8, hy + 4, hair)

        if style == "lady":
            # Flowing shoulder hair at back
            fill_rect(body, 8, hy + 4, 5, 10, hair)
            vline(body, 12, hy + 4, hy + 13, hair_d)
        elif style == "dev":
            px(body, 5, hy - 1, hair)
            px(body, 8, hy - 1, hair_hi)
            px(body, 11, hy - 1, hair)
            # Red headphone cup on side of head
            fill_rect(body, 8, hy + 6, 2, 3, PAL["RED"])
        elif style == "boss":
            hline(body, 4, 6, hy + 5, PAL["OUTLINE"])  # stern brow
            hline(body, 4, 8, hy + 6, PAL["OUTLINE"])  # glasses temple
            px(body, 5, hy + 6, PAL["PLASTIC_WHITE"])
            px(body, 4, hy + 9, hair_d)                # mustache tip

        if style != "boss":
            vline(body, 5, hy + 6, hy + 7, PAL["OUTLINE"])
            px(body, 6, hy + 8, PAL["BLUSH"])

        # Side Torso (x: 6..10)
        ty = 17 + bob
        fill_rect(body, 6, ty, 5, 6, top_c)
        vline(body, 10, ty, ty + 5, top_s)
        if style == "player":
            vline(body, 6, ty + 1, ty + 3, PAL["BLUE"])
        elif style == "boss":
            vline(body, 6, ty + 1, ty + 3, PAL["RED"])

        # Side Legs & Stride
        ly = 23 + bob
        if step == 0 or step == 2:
            if style == "lady":
                fill_rect(body, 5, ly, 6, 3, bot_c)
                fill_rect(body, 7, ly + 3, 3, 3, skin)
                hline(body, 6, 9, 29, shoe_c)
            else:
                fill_rect(body, 6, ly, 4, 6, bot_c)
                vline(body, 9, ly, 28, bot_s)
                hline(body, 5, 9, 29, shoe_c)
        else:
            # Walking stride: one leg forward, one leg back
            if style == "lady":
                fill_rect(body, 5, ly, 6, 3, bot_c)
                # Front leg + back leg
                vline(body, 6, ly + 3, 27, skin)
                hline(body, 5, 6, 28, shoe_c)
                vline(body, 9, ly + 3, 28, skin_s)
                hline(body, 9, 10, 29, shoe_c)
            else:
                fill_rect(body, 6, ly, 4, 2, bot_c)
                # Front leg
                fill_rect(body, 5, ly + 2, 2, 3, bot_c)
                hline(body, 4, 6, 28, shoe_c)
                # Back leg
                fill_rect(body, 9, ly + 2, 2, 4, bot_s)
                hline(body, 9, 10, 29, shoe_c)

        # Side Arm (drawn on top of torso with swing)
        arm_x = 7 + (-1 if step == 1 else (1 if step == 3 else 0))
        fill_rect(body, arm_x, ty + 1, 2, 4, top_s)
        hline(body, arm_x, arm_x + 1, ty + 5, skin)

        if direction == "right":
            body = body.transpose(Image.FLIP_LEFT_RIGHT)

    # Apply crisp 1px #28242c outline
    outlined = add_auto_outline(body, PAL["OUTLINE"])

    # Compose onto final 16x32 frame with soft ground shadow underneath feet
    frame = new_canvas(16, 32)
    fill_rect(frame, 4, 29, 8, 2, PAL["SHADOW"])
    hline(frame, 3, 12, 30, PAL["SHADOW"])
    frame = Image.alpha_composite(frame, outlined)
    return frame


def build_character_sheet(spec: dict) -> Image.Image:
    sheet = new_canvas(64, 128)
    directions = ["down", "left", "right", "up"]
    for row_idx, d in enumerate(directions):
        for col_idx in range(4):
            f = draw_character_frame(spec, d, col_idx)
            sheet.paste(f, (col_idx * 16, row_idx * 32))
    return sheet


def generate_tiles_and_chars():
    tileset = build_office_tileset()
    save_asset(tileset, "tilesets/office_tileset.png")

    chars = {
        "sprites/char_player.png": {
            "style": "player",
            "skin": PAL["SKIN_LIGHT"],
            "skin_shade": PAL["SKIN_LIGHT_SHADE"],
            "hair": PAL["HAIR_BROWN"],
            "hair_hi": PAL["HAIR_BROWN_HI"],
            "hair_dark": PAL["HAIR_BROWN_DARK"],
            "top": PAL["SHIRT_WHITE"],
            "top_shade": PAL["SHIRT_SHADE"],
            "bottom": PAL["PANTS_SLATE"],
            "bottom_shade": PAL["PANTS_SLATE_DARK"],
            "shoe": PAL["SHOE_BROWN"],
        },
        "sprites/char_boss.png": {
            "style": "boss",
            "skin": PAL["SKIN_MED"],
            "skin_shade": PAL["SKIN_MED_SHADE"],
            "hair": PAL["HAIR_SILVER"],
            "hair_hi": PAL["HAIR_SILVER_HI"],
            "hair_dark": PAL["HAIR_SILVER_DARK"],
            "top": PAL["SUIT_NAVY"],
            "top_shade": PAL["SUIT_NAVY_DARK"],
            "bottom": PAL["SUIT_NAVY"],
            "bottom_shade": PAL["SUIT_NAVY_DARK"],
            "shoe": PAL["SHOE_DARK"],
        },
        "sprites/char_coworker_f.png": {
            "style": "lady",
            "skin": PAL["SKIN_LIGHT"],
            "skin_shade": PAL["SKIN_LIGHT_SHADE"],
            "hair": PAL["HAIR_CHESTNUT"],
            "hair_hi": PAL["HAIR_CHESTNUT_HI"],
            "hair_dark": PAL["HAIR_CHESTNUT_DARK"],
            "top": PAL["BLOUSE_SKY"],
            "top_shade": PAL["BLOUSE_SKY_SHADE"],
            "bottom": PAL["SUIT_NAVY"],
            "bottom_shade": PAL["SUIT_NAVY_DARK"],
            "shoe": PAL["MAROON"],
        },
        "sprites/char_coworker_m.png": {
            "style": "dev",
            "skin": PAL["SKIN_TAN"],
            "skin_shade": PAL["SKIN_TAN_SHADE"],
            "hair": PAL["HAIR_CURLY"],
            "hair_hi": PAL["HAIR_CURLY_HI"],
            "hair_dark": PAL["OUTLINE"],
            "top": PAL["HOODIE_GREEN"],
            "top_shade": PAL["HOODIE_GREEN_SHADE"],
            "bottom": PAL["JEANS_BLUE"],
            "bottom_shade": PAL["JEANS_SHADE"],
            "shoe": PAL["PLASTIC_WHITE"],
        },
    }

    for rel_path, spec in chars.items():
        sheet = build_character_sheet(spec)
        save_asset(sheet, rel_path)


if __name__ == "__main__":
    generate_tiles_and_chars()
    print("Generated tileset and 4 character spritesheets successfully.")
