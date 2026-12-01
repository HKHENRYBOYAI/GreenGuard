# S13 checks (run inside check.py with a fresh page)
p = b.new_page(viewport={"width": 375, "height": 740})
p.goto(url)
wk = lambda: p.inner_text("#weekBody")
check("S13-6a", p.evaluate("document.getElementById('week').open") is False)
order_ok = p.evaluate("""(() => {
  const w = document.getElementById('week').getBoundingClientRect().top;
  const n = document.getElementById('needs').getBoundingClientRect().bottom;
  return w > n; })()""")
before = p.inner_text("#count")
p.click("#week summary")
check("S13-6", order_ok and p.inner_text("#count") == before and names(p, "#needs") == ["Peace", "Fernie", "Ivy", "Leafy"])
check("S13-1", "This week: 2026-11-20 to 2026-11-26" in wk() and "Watered this week: 6 of 10 plants" in wk(), wk())
check("S13-3", "Still dry, not watered this week: Peace, Ivy" in wk())
lines = wk().split("\n")
dry = [l for l in lines if l.startswith("Still dry")][0]
check("S13-4", "Sensor offline, moisture unknown: Cally, Basil" in wk() and "Cally" not in dry and "Basil" not in dry)
check("S13-5", not re.search(r"\b(score|grade|streak|good|bad|great|well done|times|ml|cups?|litres?)\b", wk(), re.I))
p.click("[data-water=P08]")
check("S13-2", "Watered this week: 7 of 10 plants" in wk(), wk())
p.close()
# Part D check: undo
p = b.new_page(viewport={"width": 375, "height": 740}, has_touch=True, is_mobile=True)
p.goto(url)
box = p.query_selector("[data-water=P08]").bounding_box()
x, y = box["x"]+box["width"]/2, box["y"]+box["height"]/2
p.touchscreen.tap(x, y); p.touchscreen.tap(x, y)   # double tap: Peace then Fernie
c_after = p.inner_text("#count")
p.click("[data-undo=P03]")
fern = p.query_selector("#needs [data-id=P03]")
check("D-undo", c_after == "2 plants need water today" and names(p, "#needs") == ["Fernie", "Ivy", "Leafy"]
      and fern is not None and fern.query_selector(".risk") is not None and p.inner_text("#count") == "3 plants need water today",
      f"{c_after} -> {p.inner_text('#count')} {names(p,'#needs')}")
p.close()
