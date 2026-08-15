#!/usr/bin/env python3
"""Render the SVG social card to the PNG referenced by the project page."""

from pathlib import Path

import cairosvg

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/assets/social-card.svg"
TARGET = ROOT / "docs/assets/social-card.png"


def main() -> None:
    cairosvg.svg2png(
        url=str(SOURCE),
        write_to=str(TARGET),
        output_width=1200,
        output_height=630,
    )
    print(f"rendered {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
