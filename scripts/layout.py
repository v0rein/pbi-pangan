"""Lay out all report visuals on a 1920x1080 canvas with 20px margins/gaps.
Positions only; never touches queries or formatting. Desktop reloads from disk after.
Run: python scripts/layout.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "pbi-pangan.Report/definition/pages"
M, G = 20, 20  # margin, gap
W, H = 1920, 1080
FULL = W - 2 * M  # 1880
SLICER_ORDER = {"Komoditas": 0, "Tier": 1, "Kalender": 2}
CARD_ORDER = ["Harga Terakhir", "Perubahan MoM %", "Perubahan YoY %",
              "Disparitas Provinsi", "Provinsi Termahal", "Provinsi Termurah",
              "Margin %", "Hari Terbalik %"]


def measure(v):
    q = json.dumps(v.get("query", {}), separators=(",", ":"))
    m = re.search(r'"Property":"([^"]+)"', q)
    return m.group(1) if m else ""


def card_rank(v):
    name = measure(v)
    return CARD_ORDER.index(name) if name in CARD_ORDER else 99


def entity(v):
    q = json.dumps(v.get("query", {}), separators=(",", ":"))
    m = re.search(r'"Entity":"(\w+)"', q)
    return m.group(1) if m else ""


def is_note(v):
    return "produsen hanya bermakna" in json.dumps(v, ensure_ascii=False)


def is_footer(v):
    return "Sumber: Bank Indonesia" in json.dumps(v, ensure_ascii=False)


def cols(n, y, h, total=FULL):
    w = (total - (n - 1) * G) // n
    out = []
    for i in range(n):
        x = M + i * (w + G)
        if i == n - 1:
            w_i = W - M - x  # last column absorbs rounding, ends at W-M
            out.append((x, w_i))
        else:
            out.append((x, w))
    return [(x, y, wd, h) for x, wd in out]


def place(v, path, x, y, w, h):
    d = json.loads(path.read_text(encoding="utf-8"))
    d["position"].update(x=x, y=y, width=w, height=h)
    path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    for page in sorted(PAGES.glob("*/")):
        pj = json.loads((page / "page.json").read_text(encoding="utf-8"))
        name = pj["displayName"]
        vis = []
        for vp in (page / "visuals").glob("*/visual.json"):
            v = json.loads(vp.read_text(encoding="utf-8"))["visual"]
            vis.append((vp, v, v["visualType"]))
        slicers = sorted([x for x in vis if x[2] == "slicer"], key=lambda x: SLICER_ORDER.get(entity(x[1]), 9))
        cards = sorted([x for x in vis if x[2] == "cardVisual"], key=lambda x: card_rank(x[1]))
        charts = [x for x in vis if x[2] in ("lineChart", "clusteredBarChart", "pivotTable")]
        notes = [x for x in vis if x[2] == "textbox" and is_note(x[1])]
        footers = [x for x in vis if x[2] == "textbox" and is_footer(x[1])]

        # slicer row: y=20 h=90
        for (vp, _, _), (x, y, w, h) in zip(slicers, cols(len(slicers), 20, 90)):
            place(None, vp, x, y, w, h)

        chart_top = 130
        if cards:
            for (vp, _, _), (x, y, w, h) in zip(cards, cols(len(cards), 130, 150)):
                place(None, vp, x, y, w, h)
            chart_top = 300
        if notes:  # caption under cards, above chart
            for vp, _, _ in notes:
                place(None, vp, M, chart_top, FULL, 34)
            chart_top += 44

        for vp, _, _ in charts:
            place(None, vp, M, chart_top, FULL, 1000 - chart_top)
        for vp, _, _ in footers:
            place(None, vp, M, 1010, FULL, 50)

        print(f"{name}: {len(slicers)} slicer, {len(cards)} card, {len(charts)} chart, {len(notes)} note, {len(footers)} footer")


if __name__ == "__main__":
    main()
