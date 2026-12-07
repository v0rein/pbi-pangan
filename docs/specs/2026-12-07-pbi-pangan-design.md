# pbi-pangan — design

## Intent
Portfolio piece that adds Power BI / Power Query / DAX to the user's CV for Data Eng/BI internship applications (deadlines 10–31 Dec 2026). The agent builds the model through the Power BI Modeling MCP; the user builds the report visuals in Desktop and must be able to explain every step in an interview. The explanation (`docs/walkthrough.md`) is a first-class deliverable, not an afterthought.

## Goals
- A PBIP project (git-friendly, text) over the user's own `harga-pangan` Parquet: star schema, Power Query, DAX measures, 4 report pages.
- Every DAX number shown in the README/walkthrough is cross-checked against an independent DuckDB query.
- A walkthrough the user can study: each step, why, and likely interview questions.

## Non-goals
- bps-wilayah bridge / BPS codes (measured: 34/34 provinces match by name; 14/170 kab/kota don't; city level is out anyway).
- City (kab/kota) level. Same decision as the harga-pangan web dashboard.
- Scheduled refresh, Power BI Service, Publish to web (needs a work account; see vault note).
- Recreating the harga-pangan web dashboard's features.

## Anti-goals
- A repo the user cannot explain. Anything clever that the walkthrough can't explain in plain terms is cut.
- Invented or filled-in numbers. Gaps stay gaps (harga-pangan rule).
- Committing data: `data/`, `*.parquet`, `.pbi/cache.abf`, `.pbi/localSettings.json` are git-ignored.

## Constraints
- Power BI Desktop Store 2.160 (installed). PBIP format with TMDL + PBIR.
- MCP: `@microsoft/powerbi-modeling-mcp` 1.0.1, exe run with `--start`, env `PBI_MODELING_MCP_ACCEPT_EULA=true`; Desktop must be open for refresh/DAX. Gotchas: M tables need explicit `Columns`; requests use `Definitions` lists; DAX results come back as CSV resources. (Vault: `C:\claude\References\Power BI portofolio gotchas.md`.)
- MCP cannot edit report pages/visuals: those are manual, done by the user from the walkthrough.
- Data source: local Parquet in `data/` via a Power Query parameter `DataFolder` (default `D:\Portofolio\pbi-pangan\data\`). `Parquet.Document` only supports local files reliably.
- Cross-check tool: DuckDB (Python, miniconda base env; already installed). No pandas.
- Repo docs/code/commits in English; report UI labels in Indonesian (audience = Indonesian prices). No AI trailers in commits.

## Data (measured 2026-12-07 on `data/`)
- `price`: 17,280,858 rows, 2018-01-01..2026-12-04, PK (date, tier, commodity_id, region_id), 0 withdrawn rows. After `region_level <= 1` (national + province): 5,448,122 rows.
- `tier`: 1 Pasar Tradisional, 2 Pasar Modern, 3 Pedagang Besar, 4 Produsen.
- `dim_commodity`: 21 commodities × 4 tiers, names identical across tiers (dedupe to 21 rows). Units all `kg`. 10 categories (`cat_1..cat_10`) with no name table.
- `dim_region`: region_level 0 = `0` "Semua Provinsi" (national), 1 = 34 provinces (ids `1..34`), 2 = cities (excluded).
- `spread`: 2,045,336 rows from 2018-03-26; national+province subset 885,160 rows; 57,703 of those have retail < producer (flagged, not removed).

## Model
Fact and dimension names fixed (Indonesian, used in visuals):
- `Harga` (fact, from `price`, region_level ≤ 1): Tanggal, TierID, KomoditasID, WilayahID, Harga (int IDR).
- `Margin` (fact, from `spread`, national+province): Tanggal, KomoditasID, WilayahID, Eceran (=retail), Produsen, Selisih, Rasio, Terbalik (bool: Eceran < Produsen).
- `Komoditas` (21 rows): KomoditasID, Nama, Kategori (names hand-mapped in M from the commodity names: Beras, Daging Ayam, Daging Sapi, Telur, Bawang Merah, Bawang Putih, Cabai Merah, Cabai Rawit, Minyak Goreng, Gula).
- `Wilayah` (35 rows): WilayahID, Nama, Level ("Nasional"/"Provinsi"). Province names as in source (map visual geocodes by name + country "Indonesia").
- `Tier` (4 rows): TierID, Nama.
- `Kalender`: DAX calendar 2018-01-01..2026-12-31, marked as date table; Tahun, Bulan, BulanNama, BulanKe.
Relationships single-direction, many-to-one from both facts to dimensions (Margin has no Tier).

## Measures (DAX, display folder per page)
- `Harga Rata-rata` = AVERAGE(Harga[Harga])
- `Harga Terakhir` = average price on the last date with data in the current filter context.
- `Perubahan MoM %`, `Perubahan YoY %`: monthly average vs previous month / same month last year; BLANK when the comparison period has no data.
- `Disparitas Provinsi` = max − min of province monthly average (national row excluded).
- `Provinsi Termahal` / `Provinsi Termurah`: name of the province with max/min average.
- `Margin Rata-rata` = AVERAGE(Margin[Selisih]); `Margin %` = average of Rasio − 1; `Hari Terbalik %` = share of Margin rows with Terbalik.
Exact DAX is the builder's call; behaviors above are fixed.

## Scope rules (my calls, measured 2026-12-07)
- Averages never mix tiers or the national row with provinces. Page filters:
  - Page 1 Ringkasan: Wilayah Level = Nasional; Tier slicer (single-select, default Pasar Tradisional).
  - Pages 2 and 3: Tier = Pasar Tradisional (page filter). Page 2: Level = Provinsi. Page 3: Level = Nasional.
  - Page 4: line chart Level = Nasional; `Hari Terbalik %` and `Margin %` cards Level = Provinsi.
- Measured inverted share (Eceran < Produsen): provinces 6.85% (838,489 rows), national 0.59% (46,671 rows). The card shows the province figure with the note "harga produsen hanya bermakna di daerah penghasil".
- `Disparitas Provinsi`, `Provinsi Termahal/Termurah`: BLANK unless exactly one Komoditas and one Tier in context; national row excluded via `Wilayah[Level] = "Provinsi"`; ties go to the first province alphabetically.

## Builder settles (my calls from the builder check)
- PBIP bootstrap: the user creates a blank report in Desktop and saves as `pbi-pangan.pbip` (TMDL on) before model work. The agent edits the live model through MCP; the user saves (Ctrl+S); the agent then inspects TMDL on disk. No `ExportToTmdlFolder` into the project folder.
- `check.py` runs the DuckDB side and compares against `checks/dax_results.csv`. That CSV is captured by the agent through MCP and re-captured whenever the model changes.
- All percent measures are stored as fractions (format string shows %). Tolerance: exact for counts, 1 IDR for averages, 1e-6 for fractions.
- Check parameters are pinned: commodity Cabai Rawit Merah (`com_16`), tier 1, national, year 2025 for the average; MoM for 2025-04 vs 2025-03; Disparitas for 2025-04. Only complete months are used (Dec 2026 has 4 days).
- Refresh: `Parquet.Document` does not fold, so `Harga` reads 17.3M rows before the filter. Time the first refresh of `Harga` alone. If it fails, refresh per table or raise the MCP timeout. Pre-slicing the Parquet needs the owner's OK.
- `DataFolder` parameter: test via MCP first. Value ends with `\`; M uses `DataFolder & "price.parquet"`. The trailing slash is documented in the README.
- Keys: `KomoditasID`, `WilayahID` are text on both sides; `TierID` is an integer. `Margin` is filtered with `region_id` not containing `/`. `Terbalik` = `Eceran < Produsen` (strict).
- `Kalender` columns: Tanggal, Tahun, BulanKe (int), Bulan (first-of-month date), BulanNama (Indonesian, sort by BulanKe).
- Kategori is mapped by commodity name in M; `category_id` is ignored.
- Measures live on a dedicated `_Measures` table, with one display folder per page.
- MoM/YoY: monthly averages at the month of `MAX(Kalender[Tanggal])` in context; BLANK if either month is empty.
- `Hari Terbalik %` counts rows (region-days), not calendar days; the walkthrough says so.
- `Margin %` = `AVERAGE(Rasio) - 1`, including inverted rows (negative).
- Map: verified 0 province names equal their id. If the map visual is disabled or geocodes wrongly, use a bar ranking.

## Report pages (built by the user, guided by walkthrough)
1. Ringkasan: slicers Komoditas + date range + Tier (default Pasar Tradisional); KPI cards Harga Terakhir / MoM / YoY; national line chart.
2. Antar Provinsi: map (or filled bar ranking if map visuals are disabled in Desktop settings) of province averages; Disparitas card; termahal/termurah cards.
3. Musiman: matrix heatmap Tahun × BulanNama with conditional formatting, per commodity.
4. Eceran vs Produsen: line of Eceran vs Produsen over time; Margin % card; Hari Terbalik % card with a note why (producer price only meaningful in producing regions).

## Acceptance
- Desktop opens `pbi-pangan.pbip`, refresh succeeds from `data/` with no errors.
- Row counts after refresh: Harga = 5,448,122; Margin = 885,160; Komoditas = 21; Wilayah = 35; Tier = 4 (re-measured if `data/` is replaced).
- `scripts/check.py` runs a fixed set of DuckDB queries and the same numbers via DAX (captured into `checks/dax_results.csv` through MCP) and asserts equality: at least row counts, national average Cabai Rawit Merah tier 1 for 2025, MoM % for one known month, Disparitas for one month, Hari Terbalik %. Tolerance: exact for counts, 0.01 for averages/percentages.
- Edge cases: a commodity/month with no data shows BLANK not 0; YoY in 2018 is BLANK; producer prices before 2018-03-26 absent (Margin starts then).
- `.gitignore` excludes data and cache; `git ls-files` has no `.parquet` or `cache.abf`.
- README: what, screenshots of 4 pages, model diagram screenshot, how to run (download Parquet from harga-pangan Release into `data/`, set `DataFolder`), PDF export link, source attribution "Bank Indonesia PIHPS (unofficial)" per BI terms.
- `docs/walkthrough.md`: per step (Power Query, model, each measure, each page) what was done, why, how to click it in Desktop, and 2–3 interview questions with answers.

## Definition of done
Repo `pbi-pangan` public on GitHub with PBIP, `scripts/check.py` passing, walkthrough, README with 4 page screenshots + PDF, no data or cache committed, no AI trailers.

## Approaches
- A. User builds, agent coaches: best for skill, ~1–2 weeks. Rejected by user.
- **B. Agent builds model via MCP, user builds visuals, agent explains step by step (chosen by user):** fastest (~2–3 days), interview risk covered by the walkthrough.
- C. Agent writes raw TMDL text without MCP: no live DAX validation; MCP proven working, so no reason.

## Decided by user
- Approach B; walkthrough explains every step.
- Drop the bps-wilayah bridge (accepted my proposal).
- Content and page set as proposed ("Gas").
- User handed content decisions to me; the scope rules above are my calls.

## Left to the builder
- Exact DAX, M step layout, display folders, theme colors, file layout under `scripts/`.
- Whether `Margin` is built from `spread.parquet` or recomputed from `price` in M (must match the row count above either way).
