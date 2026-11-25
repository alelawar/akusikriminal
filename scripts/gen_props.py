"""
Generates all 19 furniture & room prop PNGs:
- public/assets/props/office/ (14 files)
- public/assets/props/boss/ (5 files)
"""

from PIL import Image
from pixel_core import (
    PAL,
    boxed_rect,
    fill_rect,
    hline,
    new_canvas,
    px,
    save_asset,
    stroke_rect,
    vline,
)


def draw_wood_grain_top(img: Image.Image, x0: int, y0: int, w: int, h: int, base, hi, grain):
    fill_rect(img, x0, y0, w, h, base)
    hline(img, x0, x0 + w - 1, y0, hi)
    for gx in range(x0 + 2, x0 + w - 1, 4):
        vline(img, gx, y0 + 1, y0 + h - 2, grain)


def draw_coffee_mug(img: Image.Image, x: int, y: int):
    # 4x5 cute pixel coffee mug on white coaster
    fill_rect(img, x, y, 4, 5, PAL["OUTLINE"])
    fill_rect(img, x + 1, y + 1, 2, 3, PAL["PLASTIC_WHITE"])
    hline(img, x + 1, x + 2, y + 1, PAL["OAK_DARK"])  # coffee inside
    px(img, x + 4, y + 2, PAL["PLASTIC_WHITE"])       # mug handle


def make_player_desk(locked: bool = False) -> Image.Image:
    img = new_canvas(32, 32)
    # Soft floor drop shadow
    fill_rect(img, 2, 29, 28, 3, PAL["SHADOW"])

    # Desk tabletop (x=1..30, y=5..21)
    boxed_rect(img, 1, 5, 30, 18, PAL["OAK_TOP"])
    draw_wood_grain_top(img, 2, 6, 28, 16, PAL["OAK_TOP"], PAL["OAK_HI"], PAL["OAK_GRAIN"])

    # Desk front apron & side drawers (y=22..29)
    boxed_rect(img, 1, 21, 30, 9, PAL["OAK_SHADOW"])
    hline(img, 2, 29, 22, PAL["OAK_DARK"])
    # Left leg + right drawer unit
    fill_rect(img, 4, 23, 13, 6, PAL["SHADOW_SOLID"])  # kneehole recess
    stroke_rect(img, 18, 22, 11, 7, PAL["OUTLINE"])
    fill_rect(img, 19, 23, 9, 2, PAL["OAK_SHADOW"])
    fill_rect(img, 19, 26, 9, 2, PAL["OAK_DARK"])
    hline(img, 22, 25, 24, PAL["PLASTIC_MID"])         # drawer handle
    hline(img, 22, 25, 27, PAL["PLASTIC_MID"])

    # Monitor on top-center of desk (x=8..21, y=2..13)
    boxed_rect(img, 8, 1, 14, 11, PAL["TECH_DARK"])
    hline(img, 9, 20, 2, PAL["TECH_HI"])
    # Monitor stand
    fill_rect(img, 13, 12, 4, 2, PAL["OUTLINE"])
    hline(img, 11, 18, 13, PAL["TECH_MID"])

    # Screen content (x=10..19, y=3..9 -> 10x7 px)
    if not locked:
        fill_rect(img, 9, 3, 12, 7, PAL["SCREEN_CYAN"])
        hline(img, 9, 20, 3, PAL["BLUE_DARK"])
        # Chat window UI pixels + green ready dot
        fill_rect(img, 10, 5, 6, 2, PAL["SCREEN_CYAN_HI"])
        fill_rect(img, 13, 7, 6, 2, PAL["PLASTIC_WHITE"])
        px(img, 19, 9, PAL["GREEN_HI"])
    else:
        fill_rect(img, 9, 3, 12, 7, PAL["RED"])
        hline(img, 9, 20, 3, PAL["RED_DARK"])
        # Glowing white X / Lock symbol on red screen
        for d in range(5):
            px(img, 12 + d, 4 + d, PAL["PLASTIC_WHITE"])
            px(img, 16 - d, 4 + d, PAL["PLASTIC_WHITE"])
        # Subtle red cast on desk in front of monitor
        hline(img, 10, 19, 14, PAL["RED_HI"])

    # Keyboard (x=9..18, y=15..18) & Mouse (x=20..21, y=16..18)
    boxed_rect(img, 9, 15, 10, 4, PAL["TECH_MID"])
    for kx in range(10, 18, 2):
        px(img, kx, 16, PAL["PLASTIC_MID"])
        px(img, kx + 1, 17, PAL["TECH_DARK"])
    boxed_rect(img, 20, 16, 3, 3, PAL["TECH_MID"])
    px(img, 21, 17, PAL["PLASTIC_WHITE"])

    # Coffee mug on left side (x=3..7, y=9..13) & yellow sticky note on right
    draw_coffee_mug(img, 3, 9)
    fill_rect(img, 24, 8, 4, 4, PAL["YELLOW"])
    hline(img, 24, 27, 8, PAL["YELLOW_DARK"])

    return img


def make_cubicle_cluster() -> Image.Image:
    img = new_canvas(64, 64)
    # Floor shadow
    fill_rect(img, 2, 60, 60, 4, PAL["SHADOW"])

    # Left Desk Column (x=2..30, y=4..54) & Right Desk Column (x=33..61, y=4..54)
    boxed_rect(img, 2, 4, 29, 50, PAL["OAK_TOP"])
    draw_wood_grain_top(img, 3, 5, 27, 48, PAL["OAK_TOP"], PAL["OAK_HI"], PAL["OAK_GRAIN"])
    hline(img, 2, 30, 29, PAL["OUTLINE"])  # horizontal desk seam between top & bottom cubicles

    boxed_rect(img, 33, 4, 29, 50, PAL["OAK_TOP"])
    draw_wood_grain_top(img, 34, 5, 27, 48, PAL["OAK_TOP"], PAL["OAK_HI"], PAL["OAK_GRAIN"])
    hline(img, 33, 61, 29, PAL["OUTLINE"])

    # Front Oak Panels / Drawers at bottom (y=53..61)
    boxed_rect(img, 2, 53, 29, 8, PAL["OAK_SHADOW"])
    boxed_rect(img, 5, 55, 11, 5, PAL["OAK_DARK"])
    hline(img, 9, 12, 57, PAL["PLASTIC_MID"])

    boxed_rect(img, 33, 53, 29, 8, PAL["OAK_SHADOW"])
    boxed_rect(img, 48, 55, 11, 5, PAL["OAK_DARK"])
    hline(img, 52, 55, 57, PAL["PLASTIC_MID"])

    # Center Vertical Grey Partition Wall (x=29..34, y=1..62) like references/office.png
    boxed_rect(img, 29, 1, 6, 61, PAL["PLASTIC_MID"])
    vline(img, 30, 2, 60, PAL["PLASTIC_WHITE"])
    vline(img, 33, 2, 60, PAL["PLASTIC_DARK"])

    # 4 Side-facing Monitors mounted near center partition + Keyboards
    # Top-Left workstation (monitor at x=23..28, y=7..20; keyboard at x=16..20, y=10..19)
    for wy in (7, 33):
        # Left side monitor (facing left)
        boxed_rect(img, 23, wy, 5, 13, PAL["TECH_DARK"])
        vline(img, 24, wy + 1, wy + 11, PAL["TECH_HI"])
        vline(img, 23, wy + 2, wy + 10, PAL["BLUE"])
        boxed_rect(img, 16, wy + 2, 5, 10, PAL["TECH_MID"])
        for ky in range(wy + 3, wy + 11, 2):
            px(img, 18, ky, PAL["PLASTIC_MID"])

        # Right side monitor (facing right)
        boxed_rect(img, 36, wy, 5, 13, PAL["TECH_DARK"])
        vline(img, 39, wy + 1, wy + 11, PAL["TECH_HI"])
        vline(img, 40, wy + 2, wy + 10, PAL["BLUE"])
        boxed_rect(img, 43, wy + 2, 5, 10, PAL["TECH_MID"])
        for ky in range(wy + 3, wy + 11, 2):
            px(img, 45, ky, PAL["PLASTIC_MID"])

    # Desk accessories matching references/office.png!
    # Top-left: office phone + coffee mug
    boxed_rect(img, 7, 18, 8, 8, PAL["TECH_DARK"])
    fill_rect(img, 8, 19, 2, 6, PAL["TECH_HI"])  # handset
    px(img, 12, 20, PAL["PLASTIC_MID"])
    px(img, 12, 22, PAL["PLASTIC_MID"])
    draw_coffee_mug(img, 5, 6)

    # Bottom-left: cute mini desk plant + coffee mug
    draw_coffee_mug(img, 5, 32)
    boxed_rect(img, 7, 42, 7, 8, PAL["OAK_HI"])
    fill_rect(img, 9, 39, 3, 6, PAL["GREEN"])
    px(img, 10, 38, PAL["GREEN_HI"])
    px(img, 10, 41, PAL["PINK_NOTE"])

    # Top-right: coffee mug + stack of documents
    draw_coffee_mug(img, 54, 21)
    boxed_rect(img, 50, 7, 8, 9, PAL["PLASTIC_WHITE"])
    hline(img, 52, 55, 9, PAL["BLUE"])
    hline(img, 52, 56, 11, PAL["TECH_MID"])

    # Bottom-right: cardboard parcel / folder stack + coffee mug
    draw_coffee_mug(img, 54, 46)
    boxed_rect(img, 49, 33, 9, 10, PAL["YELLOW_DARK"])
    fill_rect(img, 50, 34, 7, 8, PAL["OAK_HI"])
    vline(img, 53, 34, 41, PAL["YELLOW"])

    return img


def make_chair_office() -> Image.Image:
    """64x32 spritesheet: 4 frames of 16x32 facing [0] Left, [1] Right, [2] Up, [3] Down."""
    sheet = new_canvas(64, 32)

    def draw_wheels(c: Image.Image):
        fill_rect(c, 3, 28, 10, 3, PAL["SHADOW"])
        vline(c, 7, 23, 27, PAL["OUTLINE"])
        vline(c, 8, 23, 27, PAL["TECH_HI"])
        hline(c, 4, 11, 27, PAL["OUTLINE"])
        px(c, 3, 28, PAL["OUTLINE"])
        px(c, 4, 28, PAL["TECH_DARK"])
        px(c, 11, 28, PAL["TECH_DARK"])
        px(c, 12, 28, PAL["OUTLINE"])
        px(c, 7, 29, PAL["OUTLINE"])

    # Frame 0: Facing LEFT (backrest on right x=10..13, seat x=3..11)
    f_left = new_canvas(16, 32)
    draw_wheels(f_left)
    boxed_rect(f_left, 3, 18, 9, 6, PAL["TECH_DARK"])
    hline(f_left, 4, 10, 19, PAL["TECH_HI"])
    boxed_rect(f_left, 10, 8, 4, 15, PAL["TECH_MID"])
    vline(f_left, 11, 9, 21, PAL["TECH_HI"])
    boxed_rect(f_left, 5, 15, 6, 3, PAL["OUTLINE"])  # armrest
    hline(f_left, 6, 9, 16, PAL["TECH_MID"])
    sheet.paste(f_left, (0, 0))

    # Frame 1: Facing RIGHT (mirror of Left)
    f_right = f_left.transpose(Image.FLIP_LEFT_RIGHT)
    sheet.paste(f_right, (16, 0))

    # Frame 2: Facing UP (backrest at front/bottom covering seat)
    f_up = new_canvas(16, 32)
    draw_wheels(f_up)
    boxed_rect(f_up, 2, 16, 12, 6, PAL["TECH_DARK"])   # armrests + seat sides
    boxed_rect(f_up, 3, 8, 10, 15, PAL["TECH_DARK"])   # tall back of chair
    fill_rect(f_up, 4, 9, 8, 12, PAL["TECH_MID"])
    hline(f_up, 5, 10, 9, PAL["TECH_HI"])
    vline(f_up, 7, 12, 20, PAL["TECH_DARK"])
    sheet.paste(f_up, (32, 0))

    # Frame 3: Facing DOWN (backrest at top, seat cushion visible in front)
    f_down = new_canvas(16, 32)
    draw_wheels(f_down)
    boxed_rect(f_down, 3, 7, 10, 11, PAL["TECH_MID"])
    hline(f_down, 4, 11, 8, PAL["TECH_HI"])
    # Armrests
    boxed_rect(f_down, 2, 14, 3, 7, PAL["TECH_DARK"])
    boxed_rect(f_down, 11, 14, 3, 7, PAL["TECH_DARK"])
    # Seat cushion
    boxed_rect(f_down, 3, 17, 10, 7, PAL["TECH_DARK"])
    fill_rect(f_down, 4, 18, 8, 4, PAL["TECH_MID"])
    hline(f_down, 4, 11, 18, PAL["TECH_HI"])
    sheet.paste(f_down, (48, 0))

    return sheet


def make_whiteboard() -> Image.Image:
    img = new_canvas(48, 32)
    # Subtle wall drop shadow
    fill_rect(img, 2, 27, 44, 3, PAL["SHADOW"])
    # Outer silver frame (x=1..46, y=2..26)
    boxed_rect(img, 1, 2, 46, 25, PAL["PLASTIC_MID"])
    hline(img, 2, 45, 3, PAL["PLASTIC_WHITE"])
    # Inner white dry-erase surface
    boxed_rect(img, 3, 4, 42, 20, PAL["SHIRT_WHITE"])
    hline(img, 4, 43, 5, PAL["PLASTIC_MID"])

    # Left side: Rising Scam Target Bar Chart (Red & Blue bars + upward red arrow line)
    hline(img, 6, 23, 21, PAL["OUTLINE"])
    vline(img, 6, 8, 21, PAL["OUTLINE"])
    fill_rect(img, 8, 17, 3, 4, PAL["RED"])
    fill_rect(img, 12, 15, 3, 6, PAL["BLUE"])
    fill_rect(img, 16, 13, 3, 8, PAL["BLUE_DARK"])
    fill_rect(img, 20, 10, 3, 11, PAL["RED"])
    # Rising trend line
    for i, (lx, ly) in enumerate([(8, 15), (11, 13), (14, 12), (17, 10), (20, 8), (22, 7)]):
        px(img, lx, ly, PAL["RED"])
        if i < 5:
            px(img, lx + 1, ly, PAL["RED"])

    # Right side: Target Quota Checklist (green checks + text lines)
    for row_y in (9, 13, 17):
        px(img, 27, row_y + 1, PAL["GREEN"])
        px(img, 28, row_y, PAL["GREEN_HI"])
        hline(img, 31, 41, row_y, PAL["TECH_DARK"])
        hline(img, 31, 38, row_y + 1, PAL["PLASTIC_DARK"])

    # Marker tray at bottom (x=10..37, y=26..29)
    boxed_rect(img, 10, 26, 28, 4, PAL["PLASTIC_MID"])
    hline(img, 13, 17, 27, PAL["RED"])
    hline(img, 20, 24, 27, PAL["BLUE"])
    hline(img, 27, 30, 27, PAL["TECH_DARK"])
    return img


def make_wall_clock() -> Image.Image:
    img = new_canvas(16, 16)
    # Rounded square dark frame
    boxed_rect(img, 2, 1, 12, 13, PAL["TECH_DARK"])
    px(img, 2, 1, PAL["TRANSPARENT"])
    px(img, 13, 1, PAL["TRANSPARENT"])
    px(img, 2, 13, PAL["TRANSPARENT"])
    px(img, 13, 13, PAL["TRANSPARENT"])
    px(img, 3, 2, PAL["OUTLINE"])
    px(img, 12, 2, PAL["OUTLINE"])
    px(img, 3, 12, PAL["OUTLINE"])
    px(img, 12, 12, PAL["OUTLINE"])

    # White face (x=4..11, y=3..11)
    fill_rect(img, 4, 3, 8, 9, PAL["SHIRT_WHITE"])
    hline(img, 4, 11, 3, PAL["PLASTIC_MID"])
    # Clock hands (pointing ~10:10 / 2:00)
    px(img, 7, 7, PAL["OUTLINE"])
    px(img, 8, 7, PAL["OUTLINE"])
    vline(img, 7, 4, 7, PAL["OUTLINE"])
    hline(img, 8, 10, 6, PAL["RED"])
    return img


def make_corkboard() -> Image.Image:
    img = new_canvas(48, 24)
    fill_rect(img, 2, 21, 44, 2, PAL["SHADOW"])
    boxed_rect(img, 1, 1, 46, 21, PAL["OAK_SHADOW"])
    stroke_rect(img, 2, 2, 44, 19, PAL["OAK_TOP"])
    fill_rect(img, 3, 3, 42, 17, PAL["CORK"])
    # Subtle cork speckles
    for sx, sy in [(6, 16), (15, 10), (25, 17), (34, 8), (40, 16), (20, 5)]:
        px(img, sx, sy, PAL["CORK_DARK"])

    # Mini calendars top-left
    fill_rect(img, 5, 5, 7, 6, PAL["SHIRT_WHITE"])
    hline(img, 5, 11, 5, PAL["BLUE"])
    fill_rect(img, 14, 5, 8, 6, PAL["SHIRT_WHITE"])
    hline(img, 14, 21, 5, PAL["RED"])

    # Colorful sticky notes
    fill_rect(img, 25, 5, 5, 4, PAL["YELLOW"])
    px(img, 27, 5, PAL["RED"])
    fill_rect(img, 32, 5, 5, 4, PAL["PINK_NOTE"])
    fill_rect(img, 7, 13, 5, 4, PAL["GREEN_HI"])
    fill_rect(img, 16, 12, 6, 6, PAL["YELLOW"])
    hline(img, 17, 20, 14, PAL["OAK_SHADOW"])
    fill_rect(img, 26, 12, 5, 4, PAL["BLUE_HI"])
    # Pinned photo bottom-right
    fill_rect(img, 34, 11, 8, 6, PAL["SHIRT_WHITE"])
    fill_rect(img, 35, 12, 6, 2, PAL["BLUE"])
    fill_rect(img, 35, 14, 6, 2, PAL["GREEN"])
    return img


def make_printer() -> Image.Image:
    img = new_canvas(32, 32)
    fill_rect(img, 4, 29, 24, 3, PAL["SHADOW"])
    # Side paper tray on left
    boxed_rect(img, 2, 11, 4, 11, PAL["PLASTIC_WHITE"])
    # Main body (x=5..28, y=2..30)
    boxed_rect(img, 5, 2, 23, 28, PAL["PLASTIC_WHITE"])
    # Top scanner lid (y=3..14)
    boxed_rect(img, 7, 3, 19, 11, PAL["SHIRT_WHITE"])
    stroke_rect(img, 9, 5, 15, 7, PAL["PLASTIC_MID"])
    # Dark control panel strip (y=15..19)
    boxed_rect(img, 6, 15, 21, 5, PAL["TECH_DARK"])
    fill_rect(img, 17, 16, 5, 3, PAL["GREEN_HI"])  # LCD / start button
    px(img, 9, 17, PAL["PLASTIC_MID"])
    px(img, 11, 17, PAL["PLASTIC_MID"])
    px(img, 13, 17, PAL["RED_HI"])
    # Paper output recess + bottom paper drawers (y=20..29)
    fill_rect(img, 8, 20, 17, 3, PAL["PLASTIC_DARK"])
    fill_rect(img, 10, 20, 11, 2, PAL["SHIRT_WHITE"])  # printed sheet sticking out
    hline(img, 6, 26, 24, PAL["PLASTIC_DARK"])
    hline(img, 14, 18, 22, PAL["TECH_MID"])
    hline(img, 6, 26, 27, PAL["PLASTIC_DARK"])
    hline(img, 14, 18, 26, PAL["TECH_MID"])
    return img


def make_plant() -> Image.Image:
    img = new_canvas(16, 32)
    fill_rect(img, 3, 29, 10, 3, PAL["SHADOW"])
    # Square ceramic planter pot (x=3..12, y=20..30)
    boxed_rect(img, 3, 20, 10, 10, PAL["PLASTIC_WHITE"])
    fill_rect(img, 4, 21, 8, 2, PAL["OAK_DARK"])       # dark soil visible at top
    hline(img, 4, 11, 24, PAL["PLASTIC_MID"])
    fill_rect(img, 4, 25, 8, 4, PAL["PLASTIC_MID"])
    hline(img, 5, 10, 26, PAL["PLASTIC_DARK"])

    # Lush leafy foliage (y=4..21)
    foliage = new_canvas(16, 32)
    # Back dark leaves
    fill_rect(foliage, 4, 8, 8, 12, PAL["GREEN_DARK"])
    fill_rect(foliage, 2, 11, 12, 8, PAL["GREEN_DARK"])
    # Mid leaves
    fill_rect(foliage, 5, 5, 6, 14, PAL["GREEN"])
    fill_rect(foliage, 2, 9, 5, 5, PAL["GREEN"])
    fill_rect(foliage, 9, 10, 5, 5, PAL["GREEN"])
    fill_rect(foliage, 3, 15, 10, 5, PAL["GREEN"])
    # Leaf tips & highlights
    for lx, ly in [(6, 4), (9, 5), (3, 8), (12, 8), (2, 15), (13, 15)]:
        px(foliage, lx, ly, PAL["GREEN_HI"])
    fill_rect(foliage, 6, 7, 3, 4, PAL["GREEN_HI"])
    fill_rect(foliage, 4, 12, 3, 3, PAL["GREEN_HI"])
    fill_rect(foliage, 9, 13, 3, 3, PAL["GREEN_HI"])

    from pixel_core import add_auto_outline
    foliage_outlined = add_auto_outline(foliage, PAL["OUTLINE"])
    img = Image.alpha_composite(img, foliage_outlined)
    return img


def make_bookshelf() -> Image.Image:
    img = new_canvas(48, 32)
    fill_rect(img, 2, 29, 44, 3, PAL["SHADOW"])
    # Main wooden cabinet (x=1..46, y=2..30)
    boxed_rect(img, 1, 2, 46, 28, PAL["OAK_TOP"])
    # Top surface (3/4 oblique view y=3..9)
    draw_wood_grain_top(img, 2, 3, 44, 7, PAL["OAK_TOP"], PAL["OAK_HI"], PAL["OAK_GRAIN"])
    hline(img, 1, 46, 10, PAL["OUTLINE"])

    # Shelf 1 interior (y=11..17)
    fill_rect(img, 3, 11, 42, 7, PAL["OAK_DARK"])
    # Colorful binders on Shelf 1
    binder_colors = [
        PAL["BLUE"], PAL["BLUE_DARK"], PAL["RED"], PAL["YELLOW"],
        PAL["GREEN"], PAL["MAROON"], PAL["BLUE"], PAL["RED"],
    ]
    bx = 12
    for bc in binder_colors:
        fill_rect(img, bx, 12, 3, 6, bc)
        px(img, bx + 1, 14, PAL["SHIRT_WHITE"])  # spine label dot
        vline(img, bx + 2, 12, 17, PAL["OUTLINE"])
        bx += 3
    # Paper stack on left of shelf 1
    fill_rect(img, 4, 14, 6, 4, PAL["SHIRT_WHITE"])
    hline(img, 4, 9, 14, PAL["BLUE"])

    hline(img, 2, 45, 18, PAL["OAK_TOP"])
    hline(img, 2, 45, 19, PAL["OUTLINE"])

    # Shelf 2 interior (y=20..24) + bottom drawers (y=25..29)
    fill_rect(img, 3, 20, 42, 5, PAL["OAK_DARK"])
    fill_rect(img, 4, 21, 9, 4, PAL["SHIRT_WHITE"])
    bx = 16
    for bc in [PAL["GREEN"], PAL["GREEN_HI"], PAL["RED"], PAL["BLUE"], PAL["SUIT_NAVY"], PAL["YELLOW"]]:
        fill_rect(img, bx, 20, 4, 5, bc)
        px(img, bx + 1, 22, PAL["SHIRT_WHITE"])
        vline(img, bx + 3, 20, 24, PAL["OUTLINE"])
        bx += 4

    hline(img, 2, 45, 25, PAL["OUTLINE"])
    # Two bottom drawers
    boxed_rect(img, 3, 25, 21, 5, PAL["OAK_SHADOW"])
    hline(img, 11, 15, 27, PAL["SHIRT_WHITE"])
    boxed_rect(img, 24, 25, 21, 5, PAL["OAK_SHADOW"])
    hline(img, 32, 36, 27, PAL["SHIRT_WHITE"])
    return img


def make_filing_cabinet() -> Image.Image:
    img = new_canvas(24, 32)
    fill_rect(img, 2, 29, 20, 3, PAL["SHADOW"])
    # Top surface (y=2..10)
    boxed_rect(img, 2, 2, 20, 9, PAL["HALL_LIGHT"])
    fill_rect(img, 3, 3, 18, 7, PAL["PLASTIC_WHITE"])
    hline(img, 3, 20, 9, PAL["PLASTIC_MID"])
    # Front 3 drawers (y=10..30)
    boxed_rect(img, 2, 10, 20, 20, PAL["PLASTIC_MID"])
    for dy in (11, 17, 23):
        stroke_rect(img, 4, dy, 16, 6, PAL["PLASTIC_DARK"])
        fill_rect(img, 5, dy + 1, 14, 4, PAL["HALL_MID"])
        fill_rect(img, 10, dy + 1, 4, 2, PAL["SHIRT_WHITE"])  # label card
        hline(img, 9, 14, dy + 3, PAL["TECH_DARK"])            # pull handle
    return img


def make_water_cooler() -> Image.Image:
    img = new_canvas(16, 32)
    fill_rect(img, 2, 29, 12, 3, PAL["SHADOW"])
    # Translucent blue water gallon on top (x=3..12, y=2..13)
    boxed_rect(img, 3, 2, 10, 12, PAL["BLUE"])
    fill_rect(img, 4, 3, 8, 9, PAL["BLUE_HI"])
    vline(img, 5, 4, 10, PAL["SCREEN_CYAN_HI"])  # glossy shine
    hline(img, 4, 11, 7, PAL["BLUE"])            # water level ripple
    fill_rect(img, 5, 13, 6, 2, PAL["BLUE_DARK"])

    # White cooler body (x=2..13, y=14..30)
    boxed_rect(img, 2, 14, 12, 16, PAL["PLASTIC_WHITE"])
    hline(img, 3, 12, 15, PAL["SHIRT_WHITE"])
    # Dispenser recess + red/blue hot-cold taps
    boxed_rect(img, 4, 17, 8, 6, PAL["TECH_DARK"])
    fill_rect(img, 5, 18, 2, 2, PAL["RED_HI"])
    fill_rect(img, 9, 18, 2, 2, PAL["BLUE_HI"])
    hline(img, 5, 10, 21, PAL["PLASTIC_MID"])
    # Lower cabinet seam
    hline(img, 3, 12, 25, PAL["PLASTIC_MID"])
    fill_rect(img, 3, 26, 10, 3, PAL["HALL_MID"])
    return img


def make_trash_bin() -> Image.Image:
    img = new_canvas(16, 16)
    fill_rect(img, 2, 13, 12, 3, PAL["SHADOW"])
    # Top opening (x=2..13, y=1..8) with crumpled white paper inside!
    boxed_rect(img, 2, 1, 12, 8, PAL["TECH_MID"])
    fill_rect(img, 4, 2, 8, 6, PAL["OUTLINE"])
    # Crumpled paper balls
    fill_rect(img, 5, 3, 3, 3, PAL["SHIRT_WHITE"])
    px(img, 7, 4, PAL["PLASTIC_MID"])
    fill_rect(img, 8, 4, 3, 3, PAL["SHIRT_WHITE"])
    px(img, 9, 5, PAL["PLASTIC_MID"])
    fill_rect(img, 6, 6, 3, 2, PAL["PLASTIC_WHITE"])

    # Front wire-mesh bin body (x=3..12, y=8..14)
    boxed_rect(img, 3, 8, 10, 7, PAL["TECH_DARK"])
    for my in range(9, 14):
        for mx in range(4, 12):
            if (mx + my) % 2 == 0:
                px(img, mx, my, PAL["OUTLINE"])
            else:
                px(img, mx, my, PAL["TECH_HI"])
    return img


def make_shredder() -> Image.Image:
    img = new_canvas(16, 24)
    fill_rect(img, 2, 21, 12, 3, PAL["SHADOW"])
    # Shredder dark body (x=2..13, y=7..22)
    boxed_rect(img, 2, 7, 12, 15, PAL["TECH_DARK"])
    fill_rect(img, 3, 8, 10, 5, PAL["TECH_MID"])
    # Feed slot
    hline(img, 4, 11, 10, PAL["OUTLINE"])
    px(img, 11, 8, PAL["GREEN_HI"])  # power LED

    # White scam document sticking straight into feed slot (y=1..10)
    boxed_rect(img, 5, 1, 6, 10, PAL["SHIRT_WHITE"])
    hline(img, 6, 9, 3, PAL["RED"])
    hline(img, 6, 9, 5, PAL["TECH_MID"])
    hline(img, 6, 8, 7, PAL["TECH_MID"])

    # Front bin window showing white shredded strips (y=14..20)
    boxed_rect(img, 4, 14, 8, 6, PAL["OUTLINE"])
    for sx in (5, 7, 8, 10):
        vline(img, sx, 16, 18, PAL["SHIRT_WHITE"])
    px(img, 6, 18, PAL["PLASTIC_MID"])
    return img


# ==============================================================================
# BOSS ROOM PROPS (public/assets/props/boss/)
# ==============================================================================

def make_boss_desk() -> Image.Image:
    img = new_canvas(64, 32)
    fill_rect(img, 2, 29, 60, 3, PAL["SHADOW"])
    # Grand Mahogany Desktop (x=1..62, y=4..19)
    boxed_rect(img, 1, 4, 62, 16, PAL["MAHOGANY"])
    draw_wood_grain_top(img, 2, 5, 60, 14, PAL["MAHOGANY"], PAL["MAHOGANY_HI"], PAL["MAHOGANY_DARK"])
    # Dark leather blotter mat in center
    boxed_rect(img, 20, 6, 24, 11, PAL["TECH_DARK"])
    fill_rect(img, 21, 7, 22, 9, PAL["SUIT_NAVY_DARK"])

    # Front mahogany paneled apron with gold trim (y=19..29)
    boxed_rect(img, 2, 19, 60, 11, PAL["MAHOGANY_DARK"])
    hline(img, 3, 60, 20, PAL["GOLD_DARK"])
    for px_panel in (5, 22, 43):
        stroke_rect(img, px_panel, 21, 16 if px_panel != 22 else 20, 7, PAL["MAHOGANY"])
        if px_panel == 22:
            stroke_rect(img, 24, 22, 16, 5, PAL["GOLD"])

    # Executive Laptop/Monitor facing Boss (back visible to player, x=26..37, y=2..11)
    boxed_rect(img, 26, 1, 12, 10, PAL["TECH_DARK"])
    hline(img, 27, 36, 2, PAL["TECH_HI"])
    fill_rect(img, 31, 5, 2, 2, PAL["GOLD_HI"])  # luxury laptop logo

    # Gold "BOSS" nameplate on front-left of desk (x=8..18, y=14..18)
    boxed_rect(img, 8, 13, 10, 5, PAL["GOLD"])
    hline(img, 9, 16, 14, PAL["GOLD_HI"])
    hline(img, 10, 15, 15, PAL["MAHOGANY_DARK"])

    # Evaluation red/white folders on right + coffee/whiskey glass
    boxed_rect(img, 46, 8, 10, 8, PAL["RED_DARK"])
    fill_rect(img, 47, 9, 8, 6, PAL["RED"])
    fill_rect(img, 48, 7, 8, 6, PAL["SHIRT_WHITE"])
    hline(img, 49, 54, 9, PAL["TECH_DARK"])
    draw_coffee_mug(img, 12, 6)
    return img


def make_boss_chair() -> Image.Image:
    img = new_canvas(24, 32)
    fill_rect(img, 4, 28, 16, 3, PAL["SHADOW"])
    # Wheel base
    vline(img, 11, 24, 28, PAL["OUTLINE"])
    vline(img, 12, 24, 28, PAL["TECH_HI"])
    hline(img, 6, 17, 28, PAL["OUTLINE"])
    px(img, 5, 29, PAL["OUTLINE"])
    px(img, 18, 29, PAL["OUTLINE"])

    # High-back executive leather backrest (x=4..19, y=2..20) with gold studs
    boxed_rect(img, 4, 2, 16, 19, PAL["SHOE_DARK"])
    fill_rect(img, 5, 3, 14, 16, PAL["TECH_DARK"])
    hline(img, 6, 17, 3, PAL["TECH_HI"])
    # Tufted leather pleats
    for ty in (7, 11, 15):
        hline(img, 6, 17, ty, PAL["OUTLINE"])
        px(img, 8, ty, PAL["GOLD"])
        px(img, 15, ty, PAL["GOLD"])

    # Padded armrests + wide leather seat (facing down)
    boxed_rect(img, 2, 15, 4, 8, PAL["SHOE_DARK"])
    boxed_rect(img, 18, 15, 4, 8, PAL["SHOE_DARK"])
    boxed_rect(img, 4, 18, 16, 7, PAL["SHOE_DARK"])
    fill_rect(img, 5, 19, 14, 4, PAL["TECH_MID"])
    hline(img, 6, 17, 19, PAL["TECH_HI"])
    return img


def make_boss_rug() -> Image.Image:
    img = new_canvas(64, 48)
    # Gold fringe on left & right edges (x=0..1 and x=62..63)
    for fy in range(2, 46, 2):
        hline(img, 0, 1, fy, PAL["GOLD_HI"])
        hline(img, 0, 1, fy + 1, PAL["GOLD_DARK"])
        hline(img, 62, 63, fy, PAL["GOLD_HI"])
        hline(img, 62, 63, fy + 1, PAL["GOLD_DARK"])

    # Main rug body (x=2..61, y=1..46)
    boxed_rect(img, 2, 1, 60, 46, PAL["MAROON_DARK"])
    stroke_rect(img, 4, 3, 56, 42, PAL["GOLD"])
    stroke_rect(img, 5, 4, 54, 40, PAL["GOLD_DARK"])
    fill_rect(img, 6, 5, 52, 38, PAL["MAROON"])
    stroke_rect(img, 8, 7, 48, 34, PAL["MAROON_HI"])

    # Corner gold ornaments
    for cx, cy in [(9, 8), (51, 8), (9, 36), (51, 36)]:
        fill_rect(img, cx, cy, 4, 4, PAL["GOLD"])
        fill_rect(img, cx + 1, cy + 1, 2, 2, PAL["MAROON_DARK"])

    # Center diamond medallion
    cx, cy = 32, 24
    for dy in range(-7, 8):
        span = 7 - abs(dy)
        hline(img, cx - span * 2, cx + span * 2 - 1, cy + dy, PAL["MAROON_DARK"])
    for dy in range(-5, 6):
        span = 5 - abs(dy)
        hline(img, cx - span * 2, cx + span * 2 - 1, cy + dy, PAL["GOLD"])
    for dy in range(-3, 4):
        span = 3 - abs(dy)
        hline(img, cx - span, cx + span - 1, cy + dy, PAL["MAROON_HI"])
    return img


def make_boss_safe() -> Image.Image:
    """24x32 military olive-green safe inspired by references/office-room.png."""
    img = new_canvas(24, 32)
    fill_rect(img, 2, 29, 20, 3, PAL["SHADOW"])
    # Top surface (x=2..21, y=2..14)
    boxed_rect(img, 2, 2, 20, 13, PAL["SAFE_GREEN"])
    hline(img, 3, 20, 3, PAL["SAFE_HI"])
    # Subtle metallic wear marks
    hline(img, 12, 16, 6, PAL["SAFE_DARK"])
    px(img, 7, 9, PAL["SAFE_HI"])

    # Front armored door (x=2..21, y=14..30)
    boxed_rect(img, 2, 14, 20, 16, PAL["SAFE_DARK"])
    stroke_rect(img, 4, 16, 16, 12, PAL["OUTLINE"])
    fill_rect(img, 5, 17, 14, 10, PAL["SAFE_GREEN"])
    # Heavy hinges on right side
    fill_rect(img, 19, 17, 2, 3, PAL["OUTLINE"])
    fill_rect(img, 19, 24, 2, 3, PAL["OUTLINE"])
    # Silver combination dial + handle
    fill_rect(img, 8, 19, 5, 5, PAL["PLASTIC_WHITE"])
    stroke_rect(img, 8, 19, 5, 5, PAL["OUTLINE"])
    px(img, 10, 21, PAL["RED"])  # dial center
    # Lever handle + gold trim line at bottom
    vline(img, 15, 20, 23, PAL["PLASTIC_WHITE"])
    hline(img, 14, 16, 22, PAL["PLASTIC_MID"])
    hline(img, 7, 16, 26, PAL["GOLD"])
    return img


def make_boss_wall_frame() -> Image.Image:
    """32x24 ornate gold frame: SCAMMER OF THE MONTH award."""
    img = new_canvas(32, 24)
    fill_rect(img, 3, 21, 26, 2, PAL["SHADOW"])
    boxed_rect(img, 2, 2, 28, 19, PAL["GOLD"])
    stroke_rect(img, 3, 3, 26, 17, PAL["GOLD_HI"])
    boxed_rect(img, 5, 5, 22, 13, PAL["NORTH_CREAM_HI"])

    # Mini gold trophy / star & red ribbon seal + text lines
    fill_rect(img, 8, 7, 5, 5, PAL["GOLD"])
    px(img, 10, 6, PAL["GOLD_HI"])
    vline(img, 9, 12, 15, PAL["RED"])
    vline(img, 11, 12, 15, PAL["RED"])

    hline(img, 15, 24, 8, PAL["MAROON"])
    hline(img, 15, 23, 11, PAL["TECH_DARK"])
    hline(img, 15, 24, 13, PAL["TECH_MID"])
    hline(img, 15, 21, 15, PAL["GOLD_DARK"])
    return img


def generate_all_props():
    # Office props (14)
    save_asset(make_player_desk(locked=False), "props/office/desk_player_active.png")
    save_asset(make_player_desk(locked=True), "props/office/desk_player_locked.png")
    save_asset(make_cubicle_cluster(), "props/office/desk_cubicle_cluster.png")
    save_asset(make_chair_office(), "props/office/chair_office.png")
    save_asset(make_whiteboard(), "props/office/wall_whiteboard.png")
    save_asset(make_wall_clock(), "props/office/wall_clock.png")
    save_asset(make_corkboard(), "props/office/wall_corkboard.png")
    save_asset(make_printer(), "props/office/prop_printer.png")
    save_asset(make_plant(), "props/office/prop_plant.png")
    save_asset(make_bookshelf(), "props/office/prop_bookshelf.png")
    save_asset(make_filing_cabinet(), "props/office/prop_filing_cabinet.png")
    save_asset(make_water_cooler(), "props/office/prop_water_cooler.png")
    save_asset(make_trash_bin(), "props/office/prop_trash_bin.png")
    save_asset(make_shredder(), "props/office/prop_shredder.png")

    # Boss props (5)
    save_asset(make_boss_desk(), "props/boss/boss_desk.png")
    save_asset(make_boss_chair(), "props/boss/boss_chair.png")
    save_asset(make_boss_rug(), "props/boss/boss_rug.png")
    save_asset(make_boss_safe(), "props/boss/boss_safe.png")
    save_asset(make_boss_wall_frame(), "props/boss/boss_wall_frame.png")


if __name__ == "__main__":
    generate_all_props()
    print("Generated all 19 office and boss prop assets successfully.")
