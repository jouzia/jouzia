#!/usr/bin/env python3
"""Apply the SJAH midnight/cyan theme to the generated 3D contribution SVG."""
from pathlib import Path
import re

TARGET = Path("profile-3d-contrib/profile-green-animate.svg")

THEME = """* { font-family: "Ubuntu", "Helvetica", "Arial", sans-serif; }
.fill-fg { fill: #dbeafe; }
.stroke-fg { stroke: #dbeafe; }
.fill-bg { fill: #050711; }
.stroke-bg { stroke: #101a2b; }
.fill-strong { fill: #f3f8ff; }
.fill-weak { fill: #91a3c2; }
.stroke-weak { stroke: #263650; }
.axis { stroke: #263650; }
.radar {
  stroke-width: 4px;
  stroke: #22d3ee;
  fill: #22d3ee;
  fill-opacity: 0.18;
}
.cont-top-0 { fill: #101a2b; }
.cont-left-0 { fill: #0b1220; }
.cont-right-0 { fill: #080e1b; }
.cont-top-1 { fill: #16345a; }
.cont-left-1 { fill: #102747; }
.cont-right-1 { fill: #0b1d36; }
.cont-top-2 { fill: #1c5795; }
.cont-left-2 { fill: #164477; }
.cont-right-2 { fill: #10345e; }
.cont-top-3 { fill: #168ac7; }
.cont-left-3 { fill: #116b9e; }
.cont-right-3 { fill: #0c527c; }
.cont-top-4 { fill: #25d5ed; }
.cont-left-4 { fill: #149dbd; }
.cont-right-4 { fill: #0d789d; }
"""

LANGUAGE_COLORS = {
    "#3572A5": "#3b82f6",
    "#DA5B0B": "#22d3ee",
    "#f1e05a": "#60a5fa",
    "#3178c6": "#0ea5e9",
    "#663399": "#38bdf8",
    "#444444": "#64748b",
}


def main():
    if not TARGET.exists():
        raise SystemExit(f"Missing generated SVG: {TARGET}")
    svg = TARGET.read_text(encoding="utf-8")

    svg, count = re.subn(r"<style>[\s\S]*?</style>", "<style>" + THEME + "</style>", svg, count=1)
    if count != 1:
        raise SystemExit("Could not locate the SVG style block")

    for old, new in LANGUAGE_COLORS.items():
        svg = svg.replace(old, new)

    # Add a subtle technical grid above the dark background, behind the city.
    background = '<rect x="0" y="0" width="1280" height="850" class="fill-bg"></rect>'
    grid = (
        '<defs><pattern id="sjah-grid" width="60" height="60" patternUnits="userSpaceOnUse">'
        '<path d="M 60 0 L 0 0 0 60" fill="none" stroke="#24334d" stroke-width="1" opacity="0.38"/>'
        '</pattern></defs>'
        '<rect x="0" y="0" width="1280" height="850" fill="url(#sjah-grid)" opacity="0.72"/>'
    )
    if 'id="sjah-grid"' not in svg:
        if background not in svg:
            raise SystemExit("Could not locate the SVG background rectangle")
        svg = svg.replace(background, background + grid, 1)

    TARGET.write_text(svg, encoding="utf-8")
    print(f"Applied midnight/cyan styling to {TARGET} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
