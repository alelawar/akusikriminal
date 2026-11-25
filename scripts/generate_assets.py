"""
Master Asset Pipeline Generator for Office Scam Simulator.
Generates all 33 pixel-art PNG assets specified in docs/DESIGN.md.

Usage:
    python scripts/generate_assets.py
"""

from gen_props import generate_all_props
from gen_tiles_and_chars import generate_tiles_and_chars
from gen_ui_and_portraits import generate_ui_and_portraits


def main():
    print("[1/3] Generating office_tileset.png & 4 character spritesheets...")
    generate_tiles_and_chars()
    print("[2/3] Generating 19 office & boss room props...")
    generate_all_props()
    print("[3/3] Generating 9 UI floating icons & 64x64 portraits...")
    generate_ui_and_portraits()
    print("Done! All 33 assets generated in public/assets/.")


if __name__ == "__main__":
    main()
