"""Checks every acceptance criterion in BUILD_BRIEF.txt section 3 against index.html.
Usage: python3 check.py <path-to-index.html>"""
import sys, re, pathlib
from playwright.sync_api import sync_playwright

url = pathlib.Path(sys.argv[1]).resolve().as_uri()
results = []

def check(cid, ok, note=""):
    results.append((cid, "pass" if ok else "fail", note))

def names(page, sel):
    return [e.inner_text() for e in page.query_selector_all(f"{sel} .name")]

with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_page(viewport={"width": 375, "height": 740})
    page.goto(url)
    count = lambda: page.inner_text("#count").strip()
    body = lambda: page.inner_text("body")

    # S01
    check("S01-1", names(page, "#needs") == ["Peace", "Fernie", "Ivy", "Leafy"] and count() == "4 plants need water today",
          f"{names(page,'#needs')} / {count()}")
    check("S01-2", "Spike" not in names(page, "#needs") and "Sunny" not in names(page, "#needs"))
    # S01 SHOULD NOT: no plant at/above min in list
    data = page.evaluate("plants")
    above = {p["nickname"] for p in data if p["moisture_pct"] is not None and p["moisture_pct"] >= p["moisture_min_pct"]}
    check("S01-3", not (above & set(names(page, "#needs"))))

    # S02
    leafy = page.query_selector("#needs [data-id=P01]").inner_text()
    check("S02-1", "Soil 18% - needs 25%+" in leafy and "Water today" in leafy)
    ok = True
    for c in page.query_selector_all("#needs .card"):
        t = c.inner_text().replace("At risk: dry 3+ days", "")
        nums = re.findall(r"\d+", t)
        if len(nums) != 2: ok = False
    check("S02-2", ok, "each card has only moisture + minimum numbers")
    check("S02-3", not re.search(r"\b(ml|cup|cups|litre|litres|liter|liters)\b", body(), re.I))

    # S03
    off = page.inner_text("#offline")
    check("S03-1", "Last reading 9 hours ago - check the sensor" in off and "Last reading 12 hours ago - check the sensor" in off
          and "Cally" not in names(page, "#needs") and "Basil" not in names(page, "#needs"))
    check("S03-2", "Mona" not in names(page, "#offline"))
    check("S03-3", "Water today" not in off and "At risk" not in off)

    # S05 (before taps)
    def label(pid):
        el = page.query_selector(f"[data-id={pid}] .risk")
        return el.inner_text() if el else None
    check("S05-1", all(label(p) == "At risk: dry 3+ days" for p in ["P08", "P03", "P07"]) and label("P01") is None)
    check("S05-3", not re.search(r"is covered|will be replaced|qualifies for replacement", body(), re.I))

    # S04
    page.click("[data-water=P08]")
    check("S04-1", "Peace" not in names(page, "#needs") and count() == "3 plants need water today"
          and "Watered" in page.inner_text("#done [data-id=P08]"), count())
    check("S04-2", page.query_selector("#done [data-id=P08] [data-water]") is None and "I watered it" not in page.inner_text("#done [data-id=P08]"))

    # S05-2
    page.click("[data-water=P07]")
    check("S05-2", page.query_selector("#done [data-id=P07] .risk") is None)

    # Extra: run any added checks file
    extra = pathlib.Path(__file__).with_name("check_extra.py")
    if extra.exists():
        exec(extra.read_text(), {"page": page, "b": b, "url": url, "check": check, "names": names, "re": re})
    b.close()

for r in results:
    print(f"{r[0]:8} {r[1]:5} {r[2]}")
print(f"PASS {sum(r[1]=='pass' for r in results)}/{len(results)}")
