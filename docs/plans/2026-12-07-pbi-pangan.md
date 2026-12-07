# pbi-pangan Implementation Plan

> **For agentic workers:** Implement task-by-task in order; tick each checkbox (`- [ ]`) and commit when its task passes.

**Goal:** A PBIP Power BI project over local harga-pangan Parquet: star schema + Power Query + DAX built through the Power BI Modeling MCP, numbers proven against DuckDB, visuals built by the user from a walkthrough.

**Architecture:** Power BI Desktop holds the live model; the agent drives it with `@microsoft/powerbi-modeling-mcp` through a small stdio helper (`scripts/mcp.mjs`), the same way it was proven on 2026-12-07. The user saves (Ctrl+S) so TMDL lands on disk and in git. `scripts/check.py` compares DuckDB answers with DAX answers captured through MCP.

**Tech Stack:** Power BI Desktop Store 2.160 (PBIP, TMDL, PBIR), powerbi-modeling-mcp 1.0.1, Node 26 (helper only), Python + duckdb (miniconda base, no pandas).

**Spec:** `docs/specs/2026-12-07-pbi-pangan-design.md`

## Global Constraints
- MCP exe: `%LOCALAPPDATA%\npm-cache\_npx\<hash>\node_modules\@microsoft\powerbi-modeling-mcp-win32-x64\dist\powerbi-modeling-mcp.exe --start`, env `PBI_MODELING_MCP_ACCEPT_EULA=true`. Desktop must be open for refresh and DAX.
- M tables are created with explicit `Columns`; requests use `Definitions` lists; JSON built with `json.dumps`/`JSON.stringify`, never hand-escaped Windows paths.
- Table names: `Harga`, `Margin`, `Komoditas`, `Wilayah`, `Tier`, `Kalender`, `_Measures`. Column and measure names exactly as in the spec "Model" and "Measures" sections.
- Keys: `KomoditasID`, `WilayahID` text; `TierID` int64.
- Report labels Indonesian; repo docs, code, commits English. No `Co-Authored-By` / "Generated with" lines in commits or PRs.
- Never committed: `data/`, `*.parquet`, `**/.pbi/cache.abf`, `**/.pbi/localSettings.json`, `checks/*.tmp`.
- Acceptance counts: Harga 5,448,122; Margin 885,160; Komoditas 21; Wilayah 35; Tier 4.
- Percent measures are fractions with a % format string. Tolerances: counts exact, averages 1 IDR, fractions 1e-6.
- Attribution string in README and report footer: "Sumber: Bank Indonesia, PIHPS (tidak resmi)".

## Review Focus
1. Unfiltered context (no Tier, no Level): `Harga Rata-rata` must not silently mix tiers — page filters cover the report; the walkthrough states this. Test: Task 3 check `avg_nat_t1_com16_2025` runs with explicit filters.
2. Month with no data (e.g. a commodity gap): MoM/YoY return BLANK, not 0 or ±100%. Test: Task 3 check `yoy_2018_blank`.
3. Desktop not open / port changed: helper fails loudly with "no Power BI Desktop instance", never connects to a stale port. Test: Task 0 step 3.
4. `data/` replaced with newer Parquet: counts change; `check.py` reports the mismatch instead of passing. Test: Task 3 compares fresh DuckDB counts with captured DAX counts, not hard-coded ones.
5. Full 17.3M-row read on refresh: refresh of `Harga` alone is timed; if it exceeds the helper timeout the helper reports a timeout, not success. Test: Task 1 step 4.

## Verification
| Claim | Check | Expected | Owner |
|---|---|---|---|
| MCP reaches Desktop | `node scripts/mcp.mjs connection_operations '{"operation":"ListLocalInstances"}'` | 1 instance, parent PBIDesktop | agent |
| Refresh works from `data/` | `model_operations RefreshWithXMLA` then COUNTROWS per table | counts in Global Constraints | agent |
| DAX = DuckDB | `python scripts/check.py` | exit 0, every row `OK` | agent |
| Nothing sensitive committed | `git ls-files \| grep -E '\.parquet$\|cache\.abf\|localSettings'` | no output | agent |
| Model saved to disk | `grep -l "measure 'Perubahan MoM %'" -r pbi-pangan.SemanticModel/definition` | 1 file | agent after user Ctrl+S |
| Visuals exist | user screenshots of 4 pages in `docs/img/` | 4 PNG | user |

---

### Task 0: Repo bootstrap + MCP helper

**Status:** not started

**Files:**
- Create: `.gitignore`, `scripts/mcp.mjs`
- Manual (user): `pbi-pangan.pbip`, `pbi-pangan.SemanticModel/`, `pbi-pangan.Report/`

**Interfaces:**
- Produces: `node scripts/mcp.mjs <tool> '<json request>' [<tool> '<json>' ...]` — connects automatically to the single running Desktop instance first (via `ListLocalInstances` then `Connect`), prints each response's text/resource content, exit 1 on any `isError` or when 0 or >1 instances. Env `MCP_TIMEOUT_MS` (default 600000).
- Produces: `node scripts/mcp.mjs --file req.json` where req.json is `[{"tool":..., "request":{...}}]` (for long M expressions).

**Done means:** files listed, helper output of ListLocalInstances, git log one commit.

- [ ] Step 1: `git init`; `.gitignore` with the never-committed list from Global Constraints.
- [ ] Step 2: User: open Desktop → File → Save As → `D:\Portofolio\pbi-pangan\pbi-pangan.pbip` (Options → Preview features: TMDL format on if offered). Agent verifies `pbi-pangan.SemanticModel/definition/` exists.
- [ ] Step 3: Write `scripts/mcp.mjs` (locates exe by globbing the npx cache; reinstalls via `npx -y @microsoft/powerbi-modeling-mcp@1.0.1 --help` if missing). With Desktop closed run ListLocalInstances → expect exit 1 "no Power BI Desktop instance". With Desktop open → exit 0, 1 instance.
- [ ] Step 4: Commit `chore: bootstrap pbip project and mcp helper`.

### Task 1: Power Query — parameter, dimensions, facts

**Status:** not started

**Files:** model only (via MCP); after user Ctrl+S: `pbi-pangan.SemanticModel/definition/**`

**Interfaces:**
- Consumes: `scripts/mcp.mjs --file`.
- Produces: tables `Komoditas(KomoditasID, Nama, Kategori)`, `Wilayah(WilayahID, Nama, Level)`, `Tier(TierID, Nama)`, `Harga(Tanggal, TierID, KomoditasID, WilayahID, Harga)`, `Margin(Tanggal, KomoditasID, WilayahID, Eceran, Produsen, Selisih, Rasio, Terbalik)`; named expression `DataFolder` (text, `D:\Portofolio\pbi-pangan\data\`).

**Done means:** COUNTROWS output for all 5 tables, refresh duration of `Harga`.

- [ ] Step 1: Create named expression `DataFolder` (M parameter, `IsParameterQuery=true`). Verify with `named_expression_operations List`.
- [ ] Step 2: Create `Tier` (`#table`, names from spec), `Komoditas` (dedupe `dim_commodity` on commodity_id; `Kategori` by name prefix: Beras, Daging Ayam, Daging Sapi, Telur, Bawang Merah, Bawang Putih, Cabai Merah, Cabai Rawit, Minyak Goreng, Gula), `Wilayah` (`region_level <= 1`, Level "Nasional" when 0 else "Provinsi"). Each reads `DataFolder & "<file>.parquet"`.
- [ ] Step 3: Create `Harga` (filter `region_level <= 1` and `not withdrawn`, keep 5 columns, rename `price_idr`→`Harga`) and `Margin` (filter `region_id` without `/`, rename per spec, `Terbalik = Eceran < Produsen`). Types: Tanggal date, Harga/Eceran/Produsen/Selisih int64, Rasio double, Terbalik boolean.
- [ ] Step 4: Refresh `Harga` alone with timing; then full refresh. Expected counts: Harga 5,448,122 · Margin 885,160 · Komoditas 21 · Wilayah 35 · Tier 4. `EVALUATE FILTER(Komoditas, ISBLANK(Komoditas[Kategori]))` returns 0 rows.
- [ ] Step 5: User Ctrl+S; agent confirms 5 table `.tmdl` files + `expressions.tmdl` with `DataFolder`. Commit `feat: power query tables over harga-pangan parquet`.

### Task 2: Kalender, relationships, measures

**Status:** not started

**Interfaces:**
- Consumes: Task 1 tables.
- Produces: `Kalender(Tanggal, Tahun, BulanKe, Bulan, BulanNama)` marked as date table, BulanNama sorted by BulanKe; relationships Harga/Margin → Kalender, Komoditas, Wilayah; Harga → Tier (many-to-one, single). `_Measures` measures: `Harga Rata-rata`, `Harga Terakhir`, `Perubahan MoM %`, `Perubahan YoY %`, `Disparitas Provinsi`, `Provinsi Termahal`, `Provinsi Termurah`, `Margin Rata-rata`, `Margin %`, `Hari Terbalik %`, display folders `1 Ringkasan`, `2 Antar Provinsi`, `4 Eceran vs Produsen`.

**Done means:** relationship list, measure list, one DAX smoke result per measure.

- [ ] Step 1: `Kalender` as DAX calculated table 2018-01-01..2026-12-31; BulanNama via `SWITCH` (Januari..Desember); mark as date table; sort-by-column.
- [ ] Step 2: Relationships as above; verify with `relationship_operations List` (7 rows: Harga→Kalender/Komoditas/Wilayah/Tier, Margin→Kalender/Komoditas/Wilayah).
- [ ] Step 3: `_Measures` table + measures, behaviours exactly per spec "Measures" + "Scope rules" (BLANK guards, fraction outputs, ties alphabetical).
- [ ] Step 4: Smoke: `EVALUATE SUMMARIZECOLUMNS(Kalender[Tahun], TREATAS({"com_16"},Komoditas[KomoditasID]), TREATAS({1},Tier[TierID]), TREATAS({"0"},Wilayah[WilayahID]), "avg",[Harga Rata-rata], "yoy",[Perubahan YoY %])` → 2018 yoy BLANK, other years numeric.
- [ ] Step 5: User Ctrl+S; commit `feat: calendar, relationships and dax measures`.

### Task 3: check.py — DAX vs DuckDB

**Status:** not started

**Files:** Create `scripts/check.py`, `scripts/dax_checks.json`, `checks/dax_results.csv`

**Interfaces:**
- `dax_checks.json`: list of `{"name","dax","sql","kind"}` with kind ∈ `count|avg|frac|blank`.
- `node scripts/mcp.mjs --capture scripts/dax_checks.json checks/dax_results.csv` (add to helper): runs each `dax`, writes `name,value`.
- `python scripts/check.py` → runs each `sql` in DuckDB over `data/`, compares with CSV by tolerance, prints `OK|FAIL name dax duckdb`, exit 1 on any FAIL or missing row.

**Done means:** check.py output, exit status.

- [ ] Step 1: Checks: 5 table counts; `avg_nat_t1_com16_2025` (Harga Rata-rata, com_16, tier 1, region 0, 2025); `mom_nat_t1_com16_2025_04`; `disparitas_t1_com16_2025_04`; `terbalik_prov` (expect ≈0.0685); `yoy_2018_blank` (kind blank).
- [ ] Step 2: Make one check deliberately wrong (edit sql) → check.py exits 1 with FAIL line; revert.
- [ ] Step 3: Capture + run → exit 0. Commit `test: prove dax measures against duckdb`.

### Task 4: User builds report pages (manual, guided)

**Status:** not started

**Files:** user: `pbi-pangan.Report/**`, `docs/img/{1-ringkasan,2-provinsi,3-musiman,4-margin,model}.png`, `docs/pbi-pangan.pdf`

- [ ] Step 1: Agent writes `docs/walkthrough.md` part "Membangun halaman" (click-by-click per page incl. page filters from spec "Scope rules").
- [ ] Step 2: User builds 4 pages, footer attribution, saves.
- [ ] Step 3: Agent reads PBIR JSON: 4 pages exist, page filters match Scope rules (Tier/Level), and greps visual JSON for embedded data values (none expected beyond filter literals). Screenshots + PDF export by user.
- [ ] Step 4: Commit `feat: report pages`.

### Task 5: Walkthrough + README + publish

**Status:** not started

**Files:** `docs/walkthrough.md` (complete), `README.md`

- [ ] Step 1: Walkthrough per step (Power Query, model, each measure, each page): what, why, Desktop clicks to reproduce by hand, 2–3 interview Q&A each. Written by the orchestrator (holds the context).
- [ ] Step 2: README: what/why, screenshots, model diagram, run steps (download Parquet from https://github.com/v0rein/harga-pangan/releases/tag/data into `data/`, set `DataFolder` with trailing `\`), PDF link, attribution.
- [ ] Step 3: Final: `python scripts/check.py` exit 0; `git ls-files` sensitive grep empty.
- [ ] Step 4: Ask user before creating the public GitHub repo and pushing.

## Review
- After Task 3 and at the end: `arbiter` against the spec's Definition of done, with check.py output.
- No paladin/hunter (no trust boundaries, no retries).
