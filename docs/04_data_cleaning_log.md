# Data cleaning log

Every change between the raw file and the processed tables is listed here, with what the profile showed, what was decided and why. The raw file is never edited. The evidence is in `notebooks/01_profile_raw_data.ipynb`, and each decision is marked with its number in `notebooks/02_clean_and_build_tables.ipynb`.

## What the profile found

| Check | Result |
|---|---|
| Rows and columns | 9,648 rows, 13 columns |
| Missing values | None |
| Fully duplicated rows | None |
| Spelling and stray spaces in categories | Consistent |
| Price and margin ranges | Plausible: $7 to $110, margins 10% to 80% |
| Rows with zero units | 4 |
| Total Sales against price x units | Equal on 5,758 rows, exactly ten times higher on 3,886 |
| Where the tenfold rows sit | Every in-store row, 38% of outlet rows, 20% of online rows |
| Total sales | $899,902,125 as reported, $120,166,650 from price x units |
| Operating Profit | Equals Total Sales x Operating Margin on every row, so it carries the same factor |
| Retailer ID | 4 IDs for 6 retailers. One ID covers all 6. |
| City names | 52 names but 54 city and state pairs. Charleston and Portland each appear in two states. |
| States with data | 9 in 2020, 46 in 2021, 5 in both |

## Decisions

| # | Issue | Decision | Rows affected | Why |
|---|---|---|---|---|
| C1 | Total Sales is ten times price x units on 40% of rows | Sales = price x units. Keep the reported figure beside it with a flag. | 3,886 | Price and units are the two directly recorded quantities, and their product is a believable invoice value. A flat factor of exactly ten looks like an entry or export error. Keeping both lets a reader see the difference. |
| C2 | Operating Profit carries the same factor | Operating profit = recalculated sales x operating margin | 3,886 | Profit has to be consistent with the sales figure used. The margin column is unaffected. |
| C3 | Four rows have zero units | Keep them | 4 | They are real lines and add nothing to any total. Deleting rows should need a stronger reason. |
| C4 | Retailer ID is shared by different retailers | Ignore it. Build a key from the retailer name. | All | Joining on the ID would merge retailers together. |
| C5 | Two city names appear in two states | Build the location key from city plus state | 54 locations | City alone would merge Portland, Oregon with Portland, Maine. |
| C6 | 2020 and 2021 cover different states | Do not present growth as a finding. Show the number of active states beside every trend, and flag the 5 states present in both years so the report can show how the growth figure moves. | All | Growth reads +296% on all rows, +28% for the same states, and -55% for the same state and calendar month. A number that changes sign with the definition is not a result. |
| C7 | Product is one text field, such as "Men's Street Footwear" | Split into gender, category and product group | 6 products | Each becomes a filter in the report |
| C8 | Some copies of the file have blank rows and a blank column around the header | Find the header row in code | None | Opening the file to tidy it by hand would break the rule that raw data is never edited |
| C9 | Invoices fall on 724 of 731 days | Build a calendar table with every day of 2020 and 2021 | 731 dates | Power BI time calculations need a date table with no gaps |

## Considered and left alone

| Item | Why it was left |
|---|---|
| Scaling the 3,886 rows down instead of recalculating | It gives the same numbers. Recalculating every row from price and units is one rule with no special cases. |
| Treating Total Sales as correct and price or units as wrong | Possible, and stated on the report as the open question for the data owner. It would mean in-store prices or volumes ten times those of the same products online. |
| Dropping 2020 | It would hide the coverage problem instead of showing it. The year slicer lets a reader do this themselves. |
| Operating margins as high as 80% | Unusual for retail but internally consistent, and there is nothing in the file to check them against. Noted as a limit of the source. |

## After cleaning

`scripts/03_validate_tables.py` runs 27 checks on the processed tables against the untouched source: row counts and totals reconcile, keys are unique, every fact row finds its match in each lookup table, the arithmetic holds on every row, and the calendar has no gaps. All pass. Results are in `reports/validation_report.txt`.
