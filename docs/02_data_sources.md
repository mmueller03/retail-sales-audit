# Data sources

## Source

| | |
|---|---|
| Dataset | "Adidas Sales Dataset" on Kaggle, file `Adidas US Sales Datasets.xlsx` |
| Page | https://www.kaggle.com/datasets/heemalichaudhari/adidas-sales-dataset |
| Licence | Check the licence shown on the Kaggle page before republishing the file. This repository does not include it. |
| Grain | One row per invoice line: one retailer, city, product and sales method on one date |
| Period | January 1, 2020 to December 31, 2021 |
| Obtained | November 29, 2026 |

## How to download

1. Sign in to Kaggle (a free account) and open the page above.
2. Click **Download** and unzip.
3. Save `Adidas US Sales Datasets.xlsx`, unchanged, in `data/raw/`.

## What was received

| | |
|---|---|
| Rows | 9,648 |
| Columns | 13 |
| Missing values | 0 |
| Fully duplicated rows | 0 |
| Distinct invoice dates | 724 |
| SHA-256 of the copy used | `8847e9c2c619855711298e5c03d09417e29b7d0f783a9d974807e2f688e242cd` |

**About the copy used.** Kaggle could not be reached from the machine that set this project up, so the copy in `data/raw/` came from a public GitHub mirror of the same file. It has the same name, 9,648 rows and 13 columns as the Kaggle dataset describes. Before publishing this project, download the file from Kaggle yourself, replace the copy, and run `scripts/03_validate_tables.py` after re-running the two notebooks. All 27 checks should still pass and the answer key should not change. Some copies of the file have blank rows above the header, which the code handles.

## Is this real or synthetic data?

**Treat it as illustrative practice data, not real company results.** The file was posted to Kaggle by an independent user, not by Adidas, and has no documentation of where it came from. Nothing in it can be checked against Adidas's published results, and the errors this project found (a flat tenfold factor on 40% of rows, most states appearing only in the second year) are typical of a hand-built teaching dataset. The project is about the method: auditing a file before reporting from it.

## Known limits of the source

- It is a teaching dataset with no documentation. It is not an official Adidas record, so the figures say nothing reliable about the real company.
- The Total Sales and Operating Profit columns are inflated tenfold on 40% of rows (see the cleaning log).
- Coverage is uneven: 9 states in 2020, 46 in 2021, 5 in both. Year-over-year comparisons are not meaningful.
- Retailer ID does not identify a retailer.
- There are no store, customer or cost fields.

## Refreshing

The file is a fixed extract and will not be updated. If a new version appears, replace the file in `data/raw/`, re-run the notebooks and the validation script, and compare the answer key.
