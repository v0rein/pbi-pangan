# Builds MCP request files for Task 1 (Power Query tables). Run: python scripts/build/01_tables.py <step>
import json, sys
DF = __import__("os").environ.get("PBI_DATA_FOLDER", __import__("pathlib").Path(__file__).resolve().parents[2].joinpath("data").as_posix().replace("/", chr(92)) + chr(92))

def col(n, t): return {"Name": n, "DataType": t, "SourceColumn": n}

def table(name, m, cols): return {"Name": name, "MExpression": m, "Columns": cols}

steps = {}
steps["param"] = [{"tool": "named_expression_operations", "request": {"operation": "CreateParameter",
  "Definitions": [{"Name": "DataFolder", "Kind": "M",
    "Expression": f'"{DF}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
    "Description": "Folder holding the harga-pangan parquet files. Must end with a backslash."}]}}]

TIER = '''let
    Source = #table(
        type table [TierID = Int64.Type, Nama = text],
        {{1, "Pasar Tradisional"}, {2, "Pasar Modern"}, {3, "Pedagang Besar"}, {4, "Produsen"}})
in
    Source'''

KOMODITAS = '''let
    Source = Parquet.Document(File.Contents(DataFolder & "dim_commodity.parquet")),
    Tier1 = Table.SelectRows(Source, each [tier] = 1),
    Kept = Table.SelectColumns(Tier1, {"commodity_id", "name"}),
    Renamed = Table.RenameColumns(Kept, {{"commodity_id", "KomoditasID"}, {"name", "Nama"}}),
    // Category by name prefix; source category_id has no name table.
    Prefixes = {"Beras", "Daging Ayam", "Daging Sapi", "Telur", "Bawang Merah", "Bawang Putih",
                "Cabai Merah", "Cabai Rawit", "Minyak Goreng", "Gula"},
    WithKategori = Table.AddColumn(Renamed, "Kategori",
        each List.First(List.Select(Prefixes, (p) => Text.StartsWith([Nama], p)), null), type text),
    Typed = Table.TransformColumnTypes(WithKategori, {{"KomoditasID", type text}, {"Nama", type text}})
in
    Typed'''

WILAYAH = '''let
    Source = Parquet.Document(File.Contents(DataFolder & "dim_region.parquet")),
    // National (0) + provinces (1); cities are out of scope.
    Kept = Table.SelectRows(Source, each [region_level] <= 1),
    WithLevel = Table.AddColumn(Kept, "Level", each if [region_level] = 0 then "Nasional" else "Provinsi", type text),
    Selected = Table.SelectColumns(WithLevel, {"region_id", "name", "Level"}),
    Renamed = Table.RenameColumns(Selected, {{"region_id", "WilayahID"}, {"name", "Nama"}}),
    Typed = Table.TransformColumnTypes(Renamed, {{"WilayahID", type text}, {"Nama", type text}})
in
    Typed'''

HARGA = '''let
    Source = Parquet.Document(File.Contents(DataFolder & "price.parquet")),
    // National + province rows only, and never withdrawn prices.
    Kept = Table.SelectRows(Source, each [region_level] <= 1 and not [withdrawn]),
    Selected = Table.SelectColumns(Kept, {"date", "tier", "commodity_id", "region_id", "price_idr"}),
    Renamed = Table.RenameColumns(Selected, {{"date", "Tanggal"}, {"tier", "TierID"},
        {"commodity_id", "KomoditasID"}, {"region_id", "WilayahID"}, {"price_idr", "Harga"}}),
    Typed = Table.TransformColumnTypes(Renamed, {{"Tanggal", type date}, {"TierID", Int64.Type},
        {"KomoditasID", type text}, {"WilayahID", type text}, {"Harga", Int64.Type}})
in
    Typed'''

MARGIN = '''let
    Source = Parquet.Document(File.Contents(DataFolder & "spread.parquet")),
    // spread has no region_level; city ids contain "/".
    Kept = Table.SelectRows(Source, each not Text.Contains([region_id], "/")),
    Selected = Table.SelectColumns(Kept, {"date", "commodity_id", "region_id", "retail", "producer",
        "retail_minus_producer", "retail_over_producer"}),
    Renamed = Table.RenameColumns(Selected, {{"date", "Tanggal"}, {"commodity_id", "KomoditasID"},
        {"region_id", "WilayahID"}, {"retail", "Eceran"}, {"producer", "Produsen"},
        {"retail_minus_producer", "Selisih"}, {"retail_over_producer", "Rasio"}}),
    // Flag, never drop: producer prices only mean much where the crop is grown.
    WithFlag = Table.AddColumn(Renamed, "Terbalik", each [Eceran] < [Produsen], type logical),
    Typed = Table.TransformColumnTypes(WithFlag, {{"Tanggal", type date}, {"KomoditasID", type text},
        {"WilayahID", type text}, {"Eceran", Int64.Type}, {"Produsen", Int64.Type},
        {"Selisih", Int64.Type}, {"Rasio", type number}})
in
    Typed'''

steps["dims"] = [{"tool": "table_operations", "request": {"operation": "Create", "Definitions": [
  table("Tier", TIER, [col("TierID", "int64"), col("Nama", "string")]),
  table("Komoditas", KOMODITAS, [col("KomoditasID", "string"), col("Nama", "string"), col("Kategori", "string")]),
  table("Wilayah", WILAYAH, [col("WilayahID", "string"), col("Nama", "string"), col("Level", "string")]),
]}}]
steps["facts"] = [{"tool": "table_operations", "request": {"operation": "Create", "Definitions": [
  table("Harga", HARGA, [col("Tanggal", "dateTime"), col("TierID", "int64"), col("KomoditasID", "string"),
                         col("WilayahID", "string"), col("Harga", "int64")]),
  table("Margin", MARGIN, [col("Tanggal", "dateTime"), col("KomoditasID", "string"), col("WilayahID", "string"),
                           col("Eceran", "int64"), col("Produsen", "int64"), col("Selisih", "int64"),
                           col("Rasio", "double"), col("Terbalik", "boolean")]),
]}}]

json.dump(steps[sys.argv[1]], open("checks/req.tmp", "w"), indent=1)
