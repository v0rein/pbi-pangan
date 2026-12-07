# Generates scripts/dax_checks.json: pairs of (DAX, DuckDB SQL) that must agree.
import json

M = '[Harga Rata-rata]'
def ctx(**f):  # DAX filter context as CALCULATE args
    return ", ".join(f'{k}="{v}"' if isinstance(v, str) else f'{k}={v}' for k, v in f.items())

checks = [
  # table counts
  {"name": "count_harga", "kind": "count", "dax": 'EVALUATE ROW("v", COUNTROWS(Harga))',
   "sql": "select count(*) from 'data/price.parquet' where region_level<=1 and not withdrawn"},
  {"name": "count_margin", "kind": "count", "dax": 'EVALUATE ROW("v", COUNTROWS(Margin))',
   "sql": "select count(*) from 'data/spread.parquet' where region_id not like '%/%'"},
  {"name": "count_komoditas", "kind": "count", "dax": 'EVALUATE ROW("v", COUNTROWS(Komoditas))',
   "sql": "select count(distinct commodity_id) from 'data/dim_commodity.parquet'"},
  {"name": "count_wilayah", "kind": "count", "dax": 'EVALUATE ROW("v", COUNTROWS(Wilayah))',
   "sql": "select count(*) from 'data/dim_region.parquet' where region_level<=1"},
  {"name": "count_tier", "kind": "count", "dax": 'EVALUATE ROW("v", COUNTROWS(Tier))', "sql": "select 4"},

  # national average Cabai Rawit Merah tier 1, 2025
  {"name": "avg_nat_t1_com16_2025", "kind": "avg",
   "dax": f'EVALUATE ROW("v", CALCULATE({M}, Komoditas[KomoditasID]="com_16", Tier[TierID]=1, Wilayah[WilayahID]="0", Kalender[Tahun]=2025))',
   "sql": "select avg(price_idr) from 'data/price.parquet' where commodity_id='com_16' and tier=1 and region_id='0' and year(date)=2025 and region_level<=1 and not withdrawn"},

  # MoM for 2025-04 vs 2025-03 (monthly averages, national, com_16 tier 1)
  {"name": "mom_nat_t1_com16_2025_04", "kind": "frac",
   "dax": f'EVALUATE ROW("v", CALCULATE([Perubahan MoM %], Komoditas[KomoditasID]="com_16", Tier[TierID]=1, Wilayah[WilayahID]="0", Kalender[Bulan]=DATE(2025,4,1)))',
   "sql": """with m as (select date_trunc('month', date) mo, avg(price_idr) a from 'data/price.parquet'
             where commodity_id='com_16' and tier=1 and region_id='0' and region_level<=1 and not withdrawn
             and date_trunc('month', date) in (DATE '2025-03-01', DATE '2025-04-01') group by 1)
             select (max(a) filter (where mo=DATE '2025-04-01') - max(a) filter (where mo=DATE '2025-03-01'))
                  / (max(a) filter (where mo=DATE '2025-03-01')) from m"""},

  # Disparitas (province max-min of monthly avg) com_16 tier1 2025-04
  {"name": "disparitas_t1_com16_2025_04", "kind": "avg",
   "dax": f'EVALUATE ROW("v", CALCULATE([Disparitas Provinsi], Komoditas[KomoditasID]="com_16", Tier[TierID]=1, Kalender[Bulan]=DATE(2025,4,1)))',
   "sql": """with p as (select region_id, avg(price_idr) a from 'data/price.parquet'
             where commodity_id='com_16' and tier=1 and region_level=1
             and date_trunc('month', date)=DATE '2025-04-01' and not withdrawn group by 1)
             select max(a)-min(a) from p"""},

  # Inverted share across provinces
  {"name": "terbalik_prov", "kind": "frac",
   "dax": 'EVALUATE ROW("v", CALCULATE([Hari Terbalik %], Wilayah[Level]="Provinsi"))',
   "sql": """select count(*) filter (where retail<producer)*1.0/count(*) from 'data/spread.parquet'
             where region_id not like '%/%' and region_id<>'0'"""},

  # YoY in 2018 must be blank (first year)
  {"name": "yoy_2018_blank", "kind": "blank",
   "dax": f'EVALUATE ROW("v", CALCULATE([Perubahan YoY %], Komoditas[KomoditasID]="com_16", Tier[TierID]=1, Wilayah[WilayahID]="0", Kalender[Bulan]=DATE(2018,6,1)))',
   "sql": "select 1"},  # expected handled in check.py
]
json.dump(checks, open("scripts/dax_checks.json", "w"), indent=1)
print(f"wrote {len(checks)} checks")
