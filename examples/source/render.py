"""The four sample pictures are drawings written as SVG code (shapes and gradients set down as text) by Claude Fable 5.2,
an AI by Anthropic, at the author's direction; no image generator and no photograph went into them. This turns each SVG into the PNG beside it, 1024 x 1024,
with a headless Chromium (pip install playwright; playwright install chromium), and prints the SHA-256 of what it made.
On the machine they were first made on, the PNGs come out byte for byte as the ones in examples/ (see SHA256SUMS);
another version of Chromium may differ in a few pixels of anti-aliasing."""
from pathlib import Path
import hashlib
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
with sync_playwright() as p:
    browser = p.chromium.launch(); page = browser.new_page(viewport={'width': 1024, 'height': 1024})
    for svg in sorted(here.glob('*.svg')):
        out = here / 'rendered' / (svg.stem + '.png'); out.parent.mkdir(exist_ok=True)
        page.goto(svg.as_uri()); page.screenshot(path=str(out))
        print(hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
    browser.close()
