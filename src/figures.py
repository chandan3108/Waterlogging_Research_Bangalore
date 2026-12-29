from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import json, csv

root = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((root / "results" / (name + ".json")).read_text())


a = read("plans")["floor5"]
b = read("survival")["4"]
sites = {s["id"]: s for s in read("panel")["stops"]}
ink = "#112d38"
teal = "#006e65"
rust = "#a54416"
muted = "#485961"


def chart(n, h):
    return canvas.Canvas(str(root / "paper" / (n + ".pdf")), pagesize=(250, h), invariant=1)


def txt(x, y, t, sz=8, c=ink, bold=False, align="left"):
    p.setFillColor(HexColor(c))
    p.setFont("Helvetica-Bold" if bold else "Helvetica", sz)
    {"left": p.drawString, "right": p.drawRightString, "center": p.drawCentredString}[align](
        x, y, str(t)
    )


def bar(x, y, w, h, c):
    p.setFillColor(HexColor(c))
    p.rect(x, y, w, h, stroke=0, fill=1)


p = chart("sites", 125)
for x, t in [(1, "Inspection stop"), (106, "Reports within 250 m"), (204, "Clinics")]:
    txt(x, 115, t, 8, ink, True)
bar(0, 110, 250, 0.6, ink)
for i, j in enumerate([22202, 21232, 38026, 20967, 28104, 20673]):
    s = sites[j]
    y = 97 - 15 * i
    r, h = len(s["r"]), len(s["h"])
    col = muted if i < 4 else rust if i == 4 else teal
    if i >= 4:
        bar(0, y - 3, 250, 14, "#fcf0e8" if i == 4 else "#e5f4f1")
    txt(1, y, s["name"].replace("MIll", "Mill"), 8.5, col, True)
    bar(106, y, 5.2 * r, 6, col)
    txt(174, y, r, 8.5, col, True)
    for t in range(h):
        bar(204 + t * 8, y, 6, 6, col)
    txt(236, y, h, 8.5, col, True)
txt(1, 3, "Four shared visits", 7.9, muted, True)
txt(88, 3, "Drop Sagar Hospital", 7.9, rust, True)
txt(180, 3, "Add Binny Mill", 7.9, teal, True)
p.save()
p = chart("months", 118)
rows = list(csv.DictReader(open(root / "results/validation_final.csv")))
txt(0, 108, "Held-out reports near selected stops", 8.5, ink, True)
for j, (k, col, t) in enumerate(
    [
        ("free", muted, "Reports only"),
        ("union", rust, "Five clinics"),
        ("secure", teal, "Cancellation"),
    ]
):
    bar(j * 83, 93, 7, 7, col)
    txt(10 + j * 83, 93, t, 8, col, True)
for y in [0, 5, 10]:
    yy = 23 + y * 5.3
    bar(16, yy, 233, 0.5, "#cad6d6")
    txt(12, yy - 2, y, 7.7, muted, False, "right")
for i, r in enumerate(rows):
    x = 35 + i * 38.5
    for j, (k, col) in enumerate([("free", muted), ("union", rust), ("secure", teal)]):
        h = int(r[k]) * 5.3
        bar(x - 12 + j * 8.5, 23, 7, h, col)
    txt(x, 12, ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr"][i], 8, ink, True, "center")
    txt(x, 2, "n = " + r["holdout"], 7.5, muted, False, "center")
p.save()
p = chart("distance", 132)
entries = list(csv.DictReader(open(root / "results/walking.csv")))
txt(1, 121, "Distance to clinic (m)", 9, ink, True)
for i, (label, col) in enumerate([("Direct", muted), ("Walk + offsets", teal)]):
    x = 102 + i * 62
    bar(x, 121, 7, 6, col)
    txt(x + 10, 121, label, 8, col, True)
scale = 0.31
for i, (sid, clinic, tag) in enumerate(
    [
        ("38026", "RAJAJINAGARA", "MS Building to RAJAJINAGARA"),
        ("20673", "Chamarajapet", "Binny Mill to Chamarajapet"),
        ("35396", "Chamarajapet", "Vinayaka Talkies to Chamarajapet"),
    ]
):
    e = next(z for z in entries if z["id"] == sid and z["clinic"] == clinic)
    y = 103 - 36 * i
    txt(0, y, tag, 8, ink, True)
    for j, (key, col) in enumerate([("direct_m", muted), ("adjusted_m", teal)]):
        x = scale * float(e[key])
        yy = y - 10 - 10 * j
        bar(0, yy - 1.4, x, 7.8, col)
        txt(
            x + 3 if x < 139 or x > 168 else x - 19,
            yy - 1 if x < 139 or x > 168 else yy - 0.4,
            int(round(float(e[key]))),
            7.8 if x < 139 or x > 168 else 6.8,
            col if x < 139 or x > 168 else "#ffffff",
            True,
        )
p.setStrokeColor(HexColor(rust))
p.setDash(2, 1.5)
for j in range(3):
    y = 103 - 36 * j
    p.line(500 * scale, y - 23, 500 * scale, y - 2)
txt(500 * scale, 1, "500 m limit", 7.5, rust, True, "center")
p.save()
