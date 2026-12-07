"""Fix report text that is faster to edit as JSON than by hand in Desktop.

- footer textbox: lowercase "(tidak resmi)", 10pt (was 24pt)
- slicer headers: name the field, so Komoditas and Tanggal are not both "Nama"
- matrix: give it a title

Desktop must be closed, or will reload from disk (Detect external PBIP changes).
Run: python scripts/fix_report.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "pbi-pangan.Report/definition/pages"
FOOTER = "Sumber: Bank Indonesia, PIHPS (tidak resmi)"
TABLE_HEADER = {"Komoditas": "Komoditas", "Tier": "Tingkat Pasar", "Kalender": "Periode"}


def lit(value):
    return [{"properties": {"text": {"expr": {"Literal": {"Value": f"'{value}'"}}}}}]


def entity_of(visual):
    q = json.dumps(visual.get("query", {}), separators=(",", ":"))
    m = re.search(r'"Entity":"(\w+)"', q)
    return m.group(1) if m else None


def fix(path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    v = doc.get("visual", {})
    kind = v.get("visualType")
    changed = []

    if kind == "textbox":
        for para in v.get("objects", {}).get("general", [{}])[0].get("properties", {}).get("paragraphs", []):
            for run in para.get("textRuns", []):
                if "Resmi" in run.get("value", "") or "tidak resmi" in run.get("value", ""):
                    run["value"] = FOOTER
                    run.setdefault("textStyle", {})["fontSize"] = "10pt"
                    changed.append("footer")

    if kind == "slicer":
        ent = entity_of(v)
        name = TABLE_HEADER.get(ent)
        if name and not v.get("objects", {}).get("header"):
            v.setdefault("objects", {})["header"] = lit(name)
            changed.append(f"header={name}")

    if kind == "pivotTable":
        vco = v.setdefault("visualContainerObjects", {})
        if not vco.get("title"):
            vco["title"] = lit("Harga rata-rata per bulan")
            vco["title"][0]["properties"]["show"] = {"expr": {"Literal": {"Value": "true"}}}
            changed.append("matrix title")

    if changed:
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed


def main():
    for path in sorted(PAGES.glob("*/visuals/*/visual.json")):
        done = fix(path)
        if done:
            print(f"{path.parent.parent.parent.name[:6]} {path.parent.name[:6]}: {', '.join(done)}")


if __name__ == "__main__":
    main()
