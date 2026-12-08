# Retail Sales Audit and Power BI Report

**[View the presentation →](https://mmueller03.github.io/retail-sales-audit/)** (12 slides with speaker notes beside each one)

**Business question.** Where do sales and profit come from, by channel, product, retailer and region, and can the reported numbers be trusted?

**Answer.** Not as delivered. The file reports **$900M** of sales, but its invoices support **$120M**: the sales column is exactly ten times price x units on 3,886 of 9,648 rows. Fixing it turns **online**, not in-store, into the largest channel, and shows that the apparent growth comes from more states entering the data, not more demand.

**Data.** 9,648 invoice lines for six US retailers, 2020 to 2021, from a public Kaggle file of Adidas US sales. **This is not an official Adidas record.** It was posted by an independent user with no documentation of its origin, so treat it as illustrative practice data, not real company results (details in `docs/02_data_sources.md`).

**Tools.** Python (pandas) for profiling, cleaning and validation. Power BI for the data model (Power Query, star schema), DAX measures and the report.

![Overview page](reports/screenshots/retail-1-overview.jpg)

## Workflow

| Step | What happens | Output |
|---|---|---|
| Raw retail data | 9,648 invoices, never edited | `data/raw/` (download steps in `docs/02_data_sources.md`) |
| Python data quality audit | Profile the file, find and investigate the reporting errors | `notebooks/01_profile_raw_data.ipynb` |
| Cleaning | Nine numbered decisions, each with a reason | `docs/04_data_cleaning_log.md`, `notebooks/02_clean_and_build_tables.ipynb` |
| Validation | 27 checks that the clean tables reconcile to the source | `scripts/03_validate_tables.py`, `reports/validation_report.txt` |
| Power Query and data model | Load five tables into a star schema | `docs/06_data_model_and_dax.md` |
| DAX measures and reconciliation | 20 measures; 15 key figures checked against Python, all match | `docs/06_data_model_and_dax.md`, `reports/answer_key.txt` |
| Business intelligence dashboard | Five pages: Overview, Products and retailers, Data quality, State detail (drill-through), Validation | `reports/retail_sales_audit.pbix`, `reports/screenshots/` |
| Findings | What the report shows and what to do about it | `docs/07_findings_and_recommendations.md` |

## Findings

1. **Reported sales are 7.5 times too high.** $899.9M as reported, $120.2M from price x units. Every in-store row carries the error.
2. **Online is the largest channel once sales are fixed** (37.4% of sales, 43.5% margin). The raw file makes in-store look largest.
3. **No growth figure can be trusted.** Only 5 of 50 states have sales in both years; growth swings from +296% to -55% depending on what is compared.
4. **Men's street footwear leads on both sales and margin**; West Gear and Foot Locker are the largest retailers.

Recommendations and the full numbers are in `docs/07_findings_and_recommendations.md`.

## Report pages

| Data quality | Products and retailers | Validation |
|---|---|---|
| ![](reports/screenshots/retail-3-data-quality.jpg) | ![](reports/screenshots/retail-2-products-retailers.jpg) | ![](reports/screenshots/retail-4-validation.jpg) |

## Folder layout

```
README.md                 this file
index.html, slides/       the presentation (GitHub Pages)
docs/                     01 brief, 02 data sources, 03 data dictionary, 04 cleaning log,
                          05 dashboard build guide, 06 data model and DAX, 07 findings
data/raw/                 the source file, exactly as downloaded (not committed)
data/processed/           clean tables that Power BI loads
notebooks/                01 profile, 02 clean and build
scripts/                  03 validate
reports/                  retail_sales_audit.pbix, pbip/ (the report as text), screenshots/,
                          validation_report.txt, answer_key.txt
```

## How to reproduce

1. Download `Adidas US Sales Datasets.xlsx` into `data/raw/` (steps in `docs/02_data_sources.md`).
2. `pip install -r requirements.txt`
3. Run `notebooks/01_profile_raw_data.ipynb`, then `notebooks/02_clean_and_build_tables.ipynb`.
4. `python scripts/03_validate_tables.py` (27 checks should pass).
5. Open `reports/retail_sales_audit.pbix` in Power BI Desktop (free). If it asks for data, set the `DataFolder` parameter to this repo's `data\processed\` folder and refresh.
