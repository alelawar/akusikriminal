"""
Validates all 33 pixel-art PNG assets against docs/DESIGN.md specifications,
exports public/assets/manifest.json (with locked tileset indices), and optionally
renders visual QA contact sheets to a given output directory.
"""

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "public" / "assets"

EXPECTED_ASSETS = [
    # A. Tilesets (1)
    ("tilesets/office_tileset.png", 128, 128, False),

    # B. Character Spritesheets (4)
    ("sprites/char_player.png", 64, 128, True),
    ("sprites/char_boss.png", 64, 128, True),
    ("sprites/char_coworker_f.png", 64, 128, True),
    ("sprites/char_coworker_m.png", 64, 128, True),

    # C. Office Props (14)
    ("props/office/desk_player_active.png", 32, 32, True),
    ("props/office/desk_player_locked.png", 32, 32, True),
    ("props/office/desk_cubicle_cluster.png", 64, 64, True),
    ("props/office/chair_office.png", 64, 32, True),
    ("props/office/wall_whiteboard.png", 48, 32, True),
    ("props/office/wall_clock.png", 16, 16, True),
    ("props/office/wall_corkboard.png", 48, 24, True),
    ("props/office/prop_printer.png", 32, 32, True),
    ("props/office/prop_plant.png", 16, 32, True),
    ("props/office/prop_bookshelf.png", 48, 32, True),
    ("props/office/prop_filing_cabinet.png", 24, 32, True),
    ("props/office/prop_water_cooler.png", 16, 32, True),
    ("props/office/prop_trash_bin.png", 16, 16, True),
    ("props/office/prop_shredder.png", 16, 24, True),

    # D. Boss Props (5)
    ("props/boss/boss_desk.png", 64, 32, True),
    ("props/boss/boss_chair.png", 24, 32, True),
    ("props/boss/boss_rug.png", 64, 48, False),
    ("props/boss/boss_safe.png", 24, 32, True),
    ("props/boss/boss_wall_frame.png", 32, 24, True),

    # E. UI Icons & Portraits (9)
    ("ui/icon_interact_e.png", 16, 16, True),
    ("ui/icon_alert_boss.png", 16, 16, True),
    ("ui/icon_arrow_right.png", 16, 16, True),
    ("ui/portrait_boss_neutral.png", 64, 64, False),
    ("ui/portrait_boss_happy.png", 64, 64, False),
    ("ui/portrait_boss_angry.png", 64, 64, False),
    ("ui/portrait_budi.png", 64, 64, False),
    ("ui/portrait_sri.png", 64, 64, False),
    ("ui/portrait_kevin.png", 64, 64, False),
]

TILESET_INDEX_MAP = {
    "0": {"col": 0, "row": 0, "name": "carpet_a"},
    "1": {"col": 1, "row": 0, "name": "carpet_b"},
    "2": {"col": 2, "row": 0, "name": "carpet_top_shadow"},
    "3": {"col": 3, "row": 0, "name": "boss_wood_a"},
    "4": {"col": 4, "row": 0, "name": "boss_wood_b"},
    "5": {"col": 5, "row": 0, "name": "boss_wood_top_shadow"},
    "6": {"col": 6, "row": 0, "name": "hallway_tile"},
    "7": {"col": 7, "row": 0, "name": "door_threshold"},
    "8": {"col": 0, "row": 1, "name": "north_wall_upper"},
    "9": {"col": 1, "row": 1, "name": "north_wall_upper_left_shade"},
    "10": {"col": 2, "row": 1, "name": "boss_north_wall_upper"},
    "11": {"col": 3, "row": 1, "name": "boss_north_wall_upper_left_shade"},
    "16": {"col": 0, "row": 2, "name": "north_wall_lower_baseboard"},
    "17": {"col": 1, "row": 2, "name": "north_wall_lower_outlet"},
    "18": {"col": 2, "row": 2, "name": "north_wall_lower_left_shade"},
    "19": {"col": 3, "row": 2, "name": "boss_north_wall_lower_wainscot"},
    "20": {"col": 4, "row": 2, "name": "boss_north_wall_lower_left_shade"},
    "24": {"col": 0, "row": 3, "name": "wall_solid_fill"},
    "25": {"col": 1, "row": 3, "name": "wall_outer_top"},
    "26": {"col": 2, "row": 3, "name": "wall_outer_bottom"},
    "27": {"col": 3, "row": 3, "name": "wall_outer_left"},
    "28": {"col": 4, "row": 3, "name": "wall_outer_right"},
    "29": {"col": 5, "row": 3, "name": "wall_divider_vertical"},
    "30": {"col": 6, "row": 3, "name": "wall_corner_tl"},
    "31": {"col": 7, "row": 3, "name": "wall_corner_tr"},
    "32": {"col": 0, "row": 4, "name": "wall_corner_bl"},
    "33": {"col": 1, "row": 4, "name": "wall_corner_br"},
    "34": {"col": 2, "row": 4, "name": "wall_tjunc_top"},
    "35": {"col": 3, "row": 4, "name": "wall_tjunc_bottom"},
    "36": {"col": 4, "row": 4, "name": "wall_door_cap_top"},
    "37": {"col": 5, "row": 4, "name": "wall_door_cap_bottom"},
    "38": {"col": 6, "row": 4, "name": "wall_entrance_cap_left"},
    "39": {"col": 7, "row": 4, "name": "wall_entrance_cap_right"},
    "40": {"col": 0, "row": 5, "name": "boss_door_floor_top"},
    "41": {"col": 1, "row": 5, "name": "boss_door_floor_bottom"},
    "42": {"col": 2, "row": 5, "name": "entrance_floor_left"},
    "43": {"col": 3, "row": 5, "name": "entrance_floor_right"},
}


def validate_all() -> list[str]:
    errors = []
    manifest_items = []

    for rel_path, exp_w, exp_h, needs_transparency in EXPECTED_ASSETS:
        fpath = ASSETS_DIR / rel_path
        if not fpath.exists():
            errors.append(f"MISSING: {rel_path}")
            continue

        img = Image.open(fpath)
        if img.mode != "RGBA":
            errors.append(f"MODE ERROR ({img.mode} != RGBA): {rel_path}")
        if img.size != (exp_w, exp_h):
            errors.append(f"SIZE ERROR ({img.size} != {(exp_w, exp_h)}): {rel_path}")

        pixels = list(img.get_flattened_data()) if hasattr(img, "get_flattened_data") else list(img.getdata())
        # Verify zero pure #000000 opaque pixels (DESIGN.md rule: use #28242c instead of #000000)
        pure_black = sum(1 for r, g, b, a in pixels if a > 0 and (r, g, b) == (0, 0, 0))
        if pure_black > 0:
            errors.append(f"PURE BLACK (#000000) FOUND ({pure_black} px): {rel_path}")

        if needs_transparency:
            transparent_px = sum(1 for _, _, _, a in pixels if a == 0)
            if transparent_px == 0:
                errors.append(f"NO TRANSPARENCY FOUND: {rel_path}")

        manifest_items.append(
            {
                "path": f"assets/{rel_path}",
                "width": exp_w,
                "height": exp_h,
                "category": rel_path.split("/")[0] if not rel_path.startswith("props/") else "/".join(rel_path.split("/")[:2]),
            }
        )

    manifest = {
        "project": "Office Scam Simulator",
        "tileSize": 16,
        "mapDimensions": {"cols": 22, "rows": 14, "nativeWidth": 352, "nativeHeight": 224, "scale": 3},
        "totalAssets": len(EXPECTED_ASSETS),
        "tilesetIndices": TILESET_INDEX_MAP,
        "assets": manifest_items,
    }
    (ASSETS_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return errors


def render_qa_sheets(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    # 1. Contact sheet of portraits, characters, and key props at 2x
    canvas = Image.new("RGBA", (680, 460), (30, 34, 42, 255))
    draw = ImageDraw.Draw(canvas)

    def paste_scaled(rel_path: str, x: int, y: int, scale: int = 2):
        im = Image.open(ASSETS_DIR / rel_path)
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        # Checkerboard backing
        bg = Image.new("RGBA", up.size, (52, 58, 70, 255))
        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                if ((cx // 8) + (cy // 8)) % 2 == 1:
                    ImageDraw.Draw(bg).rectangle([cx, cy, cx + 7, cy + 7], fill=(64, 72, 86, 255))
        merged = Image.alpha_composite(bg, up)
        canvas.paste(merged, (x, y))
        draw.text((x, y + up.height + 2), rel_path.split("/")[-1].replace(".png", ""), fill=(210, 220, 235, 255))

    # Row 1: 6 Portraits (64x64 @ 1x = 64, let's show @ 1x or 1.5x -> 2x = 128? 6*104 fits @ 1x=64? Let's use 1x? No, 2x for 3 rows or 1x? Wait: 64*1 = 64, let's make canvas 820x560 and show portraits @ 2x = 128!)
    canvas = Image.new("RGBA", (860, 620), (26, 30, 38, 255))
    draw = ImageDraw.Draw(canvas)

    portraits = [
        "ui/portrait_boss_neutral.png",
        "ui/portrait_boss_happy.png",
        "ui/portrait_boss_angry.png",
        "ui/portrait_budi.png",
        "ui/portrait_sri.png",
        "ui/portrait_kevin.png",
    ]
    for i, p in enumerate(portraits):
        paste_scaled(p, 14 + i * 140, 12, scale=2)

    # Row 2: 4 Character sheets (64x128 @ 2x = 128x256) + Tileset (128x128 @ 2x = 256x256)
    chars = [
        "sprites/char_player.png",
        "sprites/char_boss.png",
        "sprites/char_coworker_f.png",
        "sprites/char_coworker_m.png",
    ]
    for i, c in enumerate(chars):
        paste_scaled(c, 14 + i * 140, 168, scale=2)
    paste_scaled("tilesets/office_tileset.png", 580, 168, scale=2)

    # Row 3: Props & UI Icons @ 2x
    props_row = [
        ("props/office/desk_player_active.png", 14, 452),
        ("props/office/desk_player_locked.png", 96, 452),
        ("props/office/desk_cubicle_cluster.png", 178, 452),
        ("props/office/chair_office.png", 320, 452),
        ("props/office/wall_whiteboard.png", 462, 452),
        ("props/office/prop_bookshelf.png", 572, 452),
        ("props/boss/boss_desk.png", 682, 452),
        ("props/office/wall_corkboard.png", 320, 538),
        ("props/office/prop_printer.png", 430, 538),
        ("props/office/prop_plant.png", 508, 538),
        ("props/office/prop_water_cooler.png", 554, 538),
        ("props/office/prop_filing_cabinet.png", 600, 538),
        ("props/boss/boss_safe.png", 662, 538),
        ("props/boss/boss_chair.png", 724, 538),
        ("props/office/prop_shredder.png", 786, 538),
        ("ui/icon_interact_e.png", 14, 540),
        ("ui/icon_alert_boss.png", 64, 540),
        ("ui/icon_arrow_right.png", 114, 540),
    ]
    for p, px_x, px_y in props_row:
        paste_scaled(p, px_x, px_y, scale=2)

    canvas.save(out_dir / "asset_showcase.png")


if __name__ == "__main__":
    errs = validate_all()
    if errs:
        print("VALIDATION FAILED:")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print(f"VALIDATION PASSED: All {len(EXPECTED_ASSETS)}/33 assets match DESIGN.md specs (RGBA, exact px size, zero #000000, transparency verified).")
    if len(sys.argv) > 1:
        render_qa_sheets(Path(sys.argv[1]))
        print(f"Rendered QA showcase to {sys.argv[1]}")
