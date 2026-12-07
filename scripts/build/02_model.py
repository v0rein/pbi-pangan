# Initial build of calendar, relationships and measures (2026-12-07).
# Source of truth is now pbi-pangan.SemanticModel/definition/tables/_Measures.tmdl;
# MoM/YoY and province rankings were later fixed there (last complete month, skip blank provinces).
# Builds MCP request files for Task 2 (calendar, relationships, measures). Run: python scripts/build/02_model.py <step>
import json, sys

KALENDER = '''SELECTCOLUMNS(
    CALENDAR(DATE(2018,1,1), DATE(2026,12,31)),
    "Tanggal", [Date],
    "Tahun", YEAR([Date]),
    "BulanKe", MONTH([Date]),
    "Bulan", DATE(YEAR([Date]), MONTH([Date]), 1),
    "BulanNama", SWITCH(MONTH([Date]),
        1,"Januari", 2,"Februari", 3,"Maret", 4,"April", 5,"Mei", 6,"Juni",
        7,"Juli", 8,"Agustus", 9,"September", 10,"Oktober", 11,"November", "Desember")
)'''

steps = {}
steps["kalender"] = [{"tool": "table_operations", "request": {"operation": "Create", "Definitions": [{
    "Name": "Kalender", "DaxExpression": KALENDER}]}}]

steps["sortmark"] = [
  {"tool": "column_operations", "request": {"operation": "Update", "Definitions": [
    {"TableName": "Kalender", "Name": "BulanNama", "SortByColumn": "BulanKe"}]}},
  {"tool": "table_operations", "request": {"operation": "MarkAsDateTable",
    "MarkAsDateTableDefinitions": [{"TableName": "Kalender", "DateColumnName": "Tanggal"}]}},
]

def rel(ft, fc, tt, tc):
    return {"Name": f"{ft}_{fc}_{tt}", "FromTable": ft, "FromColumn": fc, "ToTable": tt, "ToColumn": tc,
            "FromCardinality": "Many", "ToCardinality": "One", "CrossFilteringBehavior": "OneDirection"}

steps["rels"] = [{"tool": "relationship_operations", "request": {"operation": "Create", "Definitions": [
    rel("Harga", "Tanggal", "Kalender", "Tanggal"), rel("Harga", "KomoditasID", "Komoditas", "KomoditasID"),
    rel("Harga", "WilayahID", "Wilayah", "WilayahID"), rel("Harga", "TierID", "Tier", "TierID"),
    rel("Margin", "Tanggal", "Kalender", "Tanggal"), rel("Margin", "KomoditasID", "Komoditas", "KomoditasID"),
    rel("Margin", "WilayahID", "Wilayah", "WilayahID"),
]}}]

steps["mtable"] = [{"tool": "table_operations", "request": {"operation": "Create", "Definitions": [{
    "Name": "_Measures", "DaxExpression": 'ROW("Placeholder", 1)'}]}}]

F1, F2, F4 = "1 Ringkasan", "2 Antar Provinsi", "4 Eceran vs Produsen"
PCT, IDR = "0.0%", "#,0"

def m(name, expr, folder, fmt=None, desc=None):
    d = {"Name": name, "TableName": "_Measures", "Expression": expr, "DisplayFolder": folder}
    if fmt: d["FormatString"] = fmt
    if desc: d["Description"] = desc
    return d

# Monthly average of the last month in context, so a half-finished month is not compared with a full one.
AVG_MONTH = 'VAR TglAkhir = MAX(Kalender[Tanggal])\nVAR Mth = CALCULATE(AVERAGE(Harga[Harga]), ALL(Kalender), Kalender[Bulan] = EOMONTH(TglAkhir, -1) + 1)'

MOM = f'''{AVG_MONTH}
VAR Prev = CALCULATE(AVERAGE(Harga[Harga]), ALL(Kalender), Kalender[Bulan] = EOMONTH(MAX(Kalender[Tanggal]), -2) + 1)
RETURN IF(ISBLANK(Mth) || ISBLANK(Prev), BLANK(), DIVIDE(Mth - Prev, Prev))'''

YOY = f'''{AVG_MONTH}
VAR PrevYear = CALCULATE(AVERAGE(Harga[Harga]), ALL(Kalender),
    Kalender[Bulan] = EDATE(EOMONTH(MAX(Kalender[Tanggal]), -1) + 1, -12))
RETURN IF(ISBLANK(Mth) || ISBLANK(PrevYear), BLANK(), DIVIDE(Mth - PrevYear, PrevYear))'''

# One commodity and one tier only: averaging across tiers would mix retail with producer prices.
GUARD = 'IF(HASONEVALUE(Komoditas[KomoditasID]) && HASONEVALUE(Tier[TierID]),'
PROV_AVG = 'CALCULATETABLE(ADDCOLUMNS(VALUES(Wilayah[Nama]), "@avg", CALCULATE(AVERAGE(Harga[Harga]))), Wilayah[Level] = "Provinsi")'

DISPARITAS = f'''VAR Provs = {PROV_AVG}
RETURN {GUARD} MAXX(Provs, [@avg]) - MINX(Provs, [@avg]))'''

def extreme(order):
    return f'''VAR Provs = {PROV_AVG}
VAR Ranked = TOPN(1, Provs, [@avg], {order}, Wilayah[Nama], ASC)
RETURN {GUARD} MAXX(Ranked, Wilayah[Nama]))'''

steps["measures"] = [{"tool": "measure_operations", "request": {"operation": "Create", "Definitions": [
  m("Harga Rata-rata", "AVERAGE(Harga[Harga])", F1, IDR),
  m("Harga Terakhir", 'VAR TglAkhir = CALCULATE(MAX(Harga[Tanggal]), ALLSELECTED(Kalender))\nRETURN CALCULATE(AVERAGE(Harga[Harga]), Kalender[Tanggal] = TglAkhir)', F1, IDR),
  m("Perubahan MoM %", MOM, F1, PCT, "Monthly average vs the previous month. BLANK when either month has no data."),
  m("Perubahan YoY %", YOY, F1, PCT, "Monthly average vs the same month last year. BLANK in 2018, the first year."),
  m("Disparitas Provinsi", DISPARITAS, F2, IDR, "Most expensive minus cheapest province average. BLANK unless one commodity and one tier are selected."),
  m("Provinsi Termahal", extreme("DESC"), F2, None, "Ties go to the first province alphabetically."),
  m("Provinsi Termurah", extreme("ASC"), F2, None, "Ties go to the first province alphabetically."),
  m("Margin Rata-rata", "AVERAGE(Margin[Selisih])", F4, IDR, "Retail minus producer price, in rupiah."),
  m("Margin %", "AVERAGE(Margin[Rasio]) - 1", F4, PCT, "Average of retail/producer minus 1. Inverted rows count as negative."),
  m("Hari Terbalik %", 'DIVIDE(COUNTROWS(FILTER(Margin, Margin[Terbalik])), COUNTROWS(Margin))', F4, PCT,
    "Share of region-days where retail is below producer price. Counts rows, not calendar days."),
]}}]

json.dump(steps[sys.argv[1]], open("checks/req.tmp", "w"), indent=1)
