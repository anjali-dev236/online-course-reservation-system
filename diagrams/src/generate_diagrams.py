"""
Generate every project diagram as both an editable draw.io file and an SVG image.

    python diagrams/src/generate_diagrams.py

Output:  diagrams/drawio/*.drawio   (open in https://app.diagrams.net or draw.io desktop)
         diagrams/svg/*.svg         (embedded in the documentation)
"""
from pathlib import Path

import diagrams_analysis
import diagrams_design

ROOT = Path(__file__).resolve().parents[1]


def main():
    (ROOT / "drawio").mkdir(exist_ok=True)
    (ROOT / "svg").mkdir(exist_ok=True)
    for factory in diagrams_analysis.ALL + diagrams_design.ALL:
        diagram = factory()
        (ROOT / "drawio" / f"{diagram.name}.drawio").write_text(diagram.to_drawio(), encoding="utf-8")
        (ROOT / "svg" / f"{diagram.name}.svg").write_text(diagram.to_svg(), encoding="utf-8")
        print(f"generated {diagram.name}")


if __name__ == "__main__":
    main()
