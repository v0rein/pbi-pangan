# pbi-pangan

A Power BI report on Indonesian food prices, 2018–2026, built on the public [harga-pangan](https://github.com/v0rein/harga-pangan) Parquet archive. It covers 21 strategic commodities across 34 provinces and four market tiers, from traditional retail to producer.

Fifteen checks recompute the report's key numbers with DuckDB from the source Parquet and compare them with the live DAX. The last run matched 15 of 15.

![Ringkasan](docs/img/1-ringkasan.png)

## Pages

| Page | Question it answers |
|---|---|
| **Ringkasan** | What does this commodity cost now, and how did that change month on month and year on year? |
| **Antar Provinsi** | Which provinces pay the most and the least, and how wide is the gap? |
| **Musiman** | Which months run expensive? (Chili and shallot peak before Lebaran.) |
| **Eceran vs Produsen** | How much is added between farm and shop? |

| | |
|---|---|
| ![Antar Provinsi](docs/img/2-provinsi.png) | ![Musiman](docs/img/3-musiman.png) |
| ![Eceran vs Produsen](docs/img/4-margin.png) | ![Model](docs/img/model.png) |

Full report as PDF: [`docs/pbi-pangan.pdf`](docs/pbi-pangan.pdf).

There is no public link. Power BI "Publish to web" requires a work or school account, so this repo ships the project files, screenshots, and PDF instead.

## Model

Star schema with two fact tables and four dimensions. All relationships are many-to-one with single-direction filtering.

| Table | Rows | Role |
|---|---|---|
| `Harga` | 5,448,122 | daily price per commodity, region, tier (national + provinces) |
| `Margin` | 885,160 | daily retail vs producer price per commodity and region |
| `Komoditas` | 21 | commodity name and category |
| `Wilayah` | 35 | national row + 34 provinces |
| `Tier` | 4 | Pasar Tradisional, Pasar Modern, Pedagang Besar, Produsen |
| `Kalender` | 3,287 | DAX date table, 2018–2026 |

Decisions that matter for the numbers:

- **Averages never mix tiers, or the national row with provinces.** Each page has fixed tier and level filters. Measures that compare provinces return BLANK unless exactly one commodity and one tier are selected. That is better than a confident average of rice and beef.
- **Month-over-month and year-over-year changes compare the last complete month,** so a part-finished month is never set against a full one. The source stops mid-December, so the cards read November against October. They return BLANK when either month has no data, so a gap does not look like a 100% drop.
- **Province rankings skip provinces with no data.** Producer prices only exist in producing regions, and DAX sorts BLANK lowest, so without that filter "cheapest province" would name an empty one. A regression check pins this.
- **Retail below producer price is flagged, not dropped.** 57,703 rows show it. It is 6.85% of province rows and 0.59% of national rows, because producer prices only exist where the crop is grown.

The reasoning behind every query and measure, with interview-style Q&A, is in [`docs/walkthrough.md`](docs/walkthrough.md) (Indonesian).

## Run it

Requirements: Power BI Desktop (free, Windows). The checks additionally need Node.js and Python with `duckdb`.

1. Download the Parquet files from the [harga-pangan `data` release](https://github.com/v0rein/harga-pangan/releases/tag/data) into `data/`. Data is not committed to this repo.
2. Open `pbi-pangan.pbip` in Power BI Desktop.
3. Home → Transform data → **Manage parameters** → set `DataFolder` to your `data` folder. **Keep the trailing backslash**, for example `C:\work\pbi-pangan\data\`.
4. Refresh. The full load reads 17.3M source rows and takes about 80 seconds.

## Checks

```
node scripts/mcp.mjs --capture scripts/dax_checks.json checks/dax_results.csv
python scripts/check.py
```

The first command runs 15 DAX queries against the open model through the [Power BI Modeling MCP](https://github.com/microsoft/powerbi-modeling-mcp) and saves the answers to `checks/dax_results.csv`. It needs Power BI Desktop open with this project loaded, and fetches the MCP server through `npx` on first use. The second command recomputes the same numbers with DuckDB over the Parquet and compares them: row counts and province names exactly, averages within 1 IDR, fractions within 1e-6. It exits 1 on any mismatch, on an empty capture, or when a check has no result.

The checks cover the row counts, a national average, both change measures, province disparity and rankings, retail-vs-producer margin, and the inverted share. The two measures that a review found wrong, the part-month comparison and the blank-province ranking, are pinned as regression checks.

## How it was built

The semantic model was built through the Power BI Modeling MCP rather than by clicking in Desktop. Tables, Power Query, relationships, and measures are created by command, then exported as TMDL. The report pages were built by hand in Desktop. The project is saved as PBIP, so the model is TMDL and the pages are JSON, all plain text and reviewable in git.

Design and plan: [`docs/specs/`](docs/specs/), [`docs/plans/`](docs/plans/).

## Source

Sumber: Bank Indonesia, PIHPS (tidak resmi). Prices come from Bank Indonesia's Pusat Informasi Harga Pangan Strategis via [harga-pangan](https://github.com/v0rein/harga-pangan). This project is not affiliated with or endorsed by Bank Indonesia. Data runs to 2026-12-04.
