"""
Open generated .drawio files in the real draw.io web editor (app.diagrams.net)
and capture screenshots of the editor - evidence for Exercises 4 and 5 that the
files are valid, editable Draw.io diagrams.

The diagram is passed in the URL fragment (#R...), which browsers never send to
the server, so the diagram content stays on this machine.

    python tools/drawio_editor_screenshots.py
"""
import base64
import sys
import zlib
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots" / "drawio"
DIAGRAMS = ["05_use_case_diagram", "06_class_diagram", "09_er_diagram", "03_dfd_level1"]


def compress(xml: str) -> str:
    """draw.io 'compressed' format: base64(deflateRaw(encodeURIComponent(xml)))."""
    data = quote(xml, safe="~()*!.'").encode("utf-8")
    deflater = zlib.compressobj(9, zlib.DEFLATED, -15)
    return base64.b64encode(deflater.compress(data) + deflater.flush()).decode("ascii")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1600, "height": 950})
        for name in DIAGRAMS:
            xml = (ROOT / "diagrams" / "drawio" / f"{name}.drawio").read_text(encoding="utf-8")
            page.goto("https://app.diagrams.net/?splash=0&ui=kennedy&lang=en#R" + quote(compress(xml), safe=""))
            page.wait_for_timeout(9000)
            page.keyboard.press("Escape")
            page.mouse.move(800, 500)
            page.keyboard.down("Control")             # Ctrl + wheel = zoom out
            page.mouse.wheel(0, 250)
            page.keyboard.up("Control")
            page.wait_for_timeout(600)
            page.mouse.wheel(0, -4000)                # scroll to the top of the page
            page.wait_for_timeout(1000)
            page.wait_for_timeout(1500)
            page.screenshot(path=str(OUT / f"drawio_editor_{name}.png"))
            print("captured", name)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
