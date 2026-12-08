# Findings and recommendations

**Question.** Where do sales and profit come from, by channel, product, retailer and region, and can the reported numbers be trusted?

**Short answer.** Not as delivered. The file's Total Sales column overstates sales by $780M, and once that is fixed the picture of which channel matters most reverses.

## Findings

1. **Reported sales are 7.5 times too high.** Total Sales equals price x units on 5,758 rows but is exactly ten times price x units on the other 3,886 (every in-store row, 38% of outlet rows and 20% of online rows). Reported sales are $899.9M; price x units gives $120.2M. Operating profit carries the same error.
2. **Online, not in-store, is the largest channel.** As reported, in-store is 39.6% of sales. Corrected, online is 37.4% (and the best margin, 43.5%), outlet 32.9% and in-store 29.7%.
3. **No growth figure can be trusted.** The file covers 9 states in 2020 and 46 in 2021, with only 5 in both. Growth reads +296% on all rows, +28% for the same states and -55% for the same state and month. The report shows active states next to every trend instead of a growth number.
4. **Where sales come from (corrected).** The West is the largest region (30.3%). West Gear (27.0%) and Foot Locker (24.2%) are the largest retailers; Sports Direct has the best margin (43.2%). Men's street footwear leads on both sales ($27.7M) and margin (42.0%).

## Recommendations

1. Ask the data owner how Total Sales was calculated for in-store rows, and fix the export so it matches price x units.
2. Until coverage is complete, report growth only for states present in both periods.
3. Add a price x units check to every refresh, so an error like this is caught before it reaches a dashboard.
4. Use the corrected channel view for planning: online is the largest and most profitable channel.

## How the numbers were checked

- 27 Python checks on the clean tables (`scripts/03_validate_tables.py`, results in `reports/validation_report.txt`).
- 15 report figures recomputed in DAX and compared with the Python answer key; all 15 match.

Data note: the source is a public Kaggle practice file, not an official Adidas record. See `docs/02_data_sources.md`.
