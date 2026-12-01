import sys, pathlib
from playwright.sync_api import sync_playwright
url = pathlib.Path(sys.argv[1]).resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w in [320, 360, 375, 414]:
        p = b.new_page(viewport={"width": w, "height": 740}, device_scale_factor=2, is_mobile=True, has_touch=True)
        p.goto(url)
        ov = p.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        btn = p.evaluate("Math.min(...[...document.querySelectorAll('button')].map(b=>b.getBoundingClientRect().height))")
        print(w, "overflow:", ov, "min button h:", btn)
        if w == 320: p.screenshot(path="/home/claude/tests/w320.png", full_page=True)
        p.close()
    # browser zoom 200% on a 375 px phone reflows like a 188 px wide viewport
    p = b.new_page(viewport={"width": 188, "height": 740}); p.goto(url)
    print("200% zoom (188 px) overflow:", p.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
    b.close()
