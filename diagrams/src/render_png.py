"""Render every diagrams/svg/*.svg to diagrams/png/*.png using headless Microsoft Edge (Playwright).

    python diagrams/src/render_png.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    out = ROOT / "png"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(device_scale_factor=2)
        for svg in sorted((ROOT / "svg").glob("*.svg")):
            page.goto(svg.as_uri())
            box = page.locator("svg").bounding_box()
            page.set_viewport_size({"width": int(box["width"]), "height": int(box["height"])})
            page.locator("svg").screenshot(path=str(out / f"{svg.stem}.png"))
            print("rendered", svg.stem)
        browser.close()


if __name__ == "__main__":
    main()
