"""Reproduce audit findings on throwaway copies with altered data. Usage: python3 repro.py <index.html>"""
import sys, pathlib, tempfile
from playwright.sync_api import sync_playwright
src = pathlib.Path(sys.argv[1]).read_text()
tmp = pathlib.Path(tempfile.mkdtemp())

def variant(name, old, new):
    assert old in src, name
    f = tmp / f"{name}.html"; f.write_text(src.replace(old, new)); return f.as_uri()

cases = {
 "B1_blank_moisture": ("P09,Figgy,Fiddle-leaf fig,Living room,33,30", "P09,Figgy,Fiddle-leaf fig,Living room,,30"),
 "B2_one_fine": ("P02,Spike,Snake plant,Bedroom,12,10", "P02,Spike,Snake plant,Bedroom,1,10"),
 "B3_comma_room": ("P01,Leafy,Pothos,Living room,", "P01,Leafy,Pothos,Living room, east,"),
 "B4_blank_hours": ("P07,Ivy,English ivy,Kitchen,20,30,3,2,", "P07,Ivy,English ivy,Kitchen,20,30,3,,"),
}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, (o, n) in cases.items():
        if name == "B2_one_fine":
            u = src
            for pid, row_o, row_n in [("Mona","40,30","1,30"),("Sunny","8,5","1,5"),("Figgy","33,30","1,30"),("Spike","12,10","1,10")]:
                pass
        p = b.new_page(viewport={"width":375,"height":740})
        url = variant(name, o, n)
        if name == "B2_one_fine":
            t = src
            for a, c in [("Snake plant,Bedroom,12,10","Snake plant,Bedroom,1,10"),("Monstera,Living room,40,30","Monstera,Living room,1,30"),("Succulent,Balcony,8,5","Succulent,Balcony,1,5")]:
                t = t.replace(a, c)
            f = tmp / "B2.html"; f.write_text(t); url = f.as_uri()
        p.goto(url)
        print(f"== {name}\n count: {p.inner_text('#count')}\n needs: {[e.inner_text() for e in p.query_selector_all('#needs .name')]}\n offline: {[e.inner_text() for e in p.query_selector_all('#offline .name')]}\n footer: {p.inner_text('#fine')}")
        p.close()
    # B5 keyboard focus
    p = b.new_page(viewport={"width":375,"height":740}); p.goto(pathlib.Path(sys.argv[1]).resolve().as_uri())
    p.focus("[data-water=P08]"); p.keyboard.press("Enter")
    print("== B5 focus after Enter:", p.evaluate("document.activeElement.tagName + ' ' + (document.activeElement.textContent||'').slice(0,30)"))
    # N3 done order
    p.click("[data-water=P08]") if p.query_selector("[data-water=P08]") else None
    p.click("[data-water=P07]")
    print("== N3 done order after Peace then Ivy:", [e.inner_text() for e in p.query_selector_all('#done .name')])
    b.close()
