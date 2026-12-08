# Data model and DAX measures

The Power BI report is built on a **star schema**: one table of sales facts in the middle, joined to four lookup tables that describe each sale. This layout keeps the measures simple and makes every filter (year, region, retailer, channel) work the same way on every visual.

| Table | Rows | One row per | Joined on |
|---|---|---|---|
| `fact_sales` | 9,648 | invoice line | (centre) |
| `dim_date` | 731 | calendar day, 2020 and 2021 with no gaps | `Date` |
| `dim_product` | 6 | product, split into gender, category and product group | `ProductKey` |
| `dim_retailer` | 6 | retailer (built from the name, because the file's Retailer ID is shared) | `RetailerKey` |
| `dim_geography` | 54 | city and state pair, with an `In Both Years` flag | `GeoKey` |
| `_Checks` | 15 | validation check with its expected value from Python | (not joined) |

All four relationships are one-to-many from the lookup table to `fact_sales`, filtering in one direction. **Power Query** loads the five CSV files from `data/processed/`, which the Python notebooks produce.

## Measures (20)

DAX (Data Analysis Expressions) is Power BI's formula language. A measure is a formula that recalculates for whatever the reader has filtered. All measures live in one `_Measures` table so they are easy to find.

| Measure | DAX | What it is for |
|---|---|---|
| Total Sales | `SUM ( fact_sales[Sales Amount] )` | Sales rebuilt as price x units (the corrected figure) |
| Units Sold | `SUM ( fact_sales[Units Sold] )` | Units on the invoices |
| Operating Profit | `SUM ( fact_sales[Operating Profit] )` | Profit rebuilt from corrected sales x operating margin |
| Operating Margin % | `DIVIDE ( [Operating Profit], [Total Sales] )` | Profit as a share of sales |
| Avg Price per Unit | `DIVIDE ( [Total Sales], [Units Sold] )` | Sales divided by units |
| Active States | `CALCULATE ( DISTINCTCOUNT ( dim_geography[State] ), fact_sales )` | How many states have sales in the current filter, so coverage shows beside every trend |
| Sales per Active State | `DIVIDE ( [Total Sales], [Active States] )` | Sales scaled by coverage |
| Sales Prior Year | `CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` | Same period one year earlier |
| Sales YoY % | `DIVIDE ( [Total Sales] - [Sales Prior Year], [Sales Prior Year] )` | Growth on all rows (shown only to explain why it misleads) |
| Sales YTD | `TOTALYTD ( [Total Sales], dim_date[Date] )` | Running total for the year |
| Same States Sales | `CALCULATE ( [Total Sales], dim_geography[In Both Years] = TRUE () )` | Sales from the 5 states with data in both years |
| Same States YoY % | `VAR PriorYear = CALCULATE ( [Same States Sales], SAMEPERIODLASTYEAR ( dim_date[Date] ) ) RETURN DIVIDE ( [Same States Sales] - PriorYear,...` (full text in the .tmdl file) | Growth using only states present in both years |
| Share of Sales | `DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLSELECTED () ) )` | Share of whatever is selected |
| Sales As Reported | `SUM ( fact_sales[Sales As Reported] )` | The file's original, inflated column |
| Overstatement | `[Sales As Reported] - [Total Sales]` | Reported minus corrected sales |
| Rows Not Matching | `CALCULATE ( COUNTROWS ( fact_sales ), fact_sales[Reported Matches Price x Units] = FALSE () )` | Invoices where the reported figure fails price x units |
| Actual Value | `SWITCH ( SELECTEDVALUE ( _Checks[Check] ), "Total Sales", [Total Sales], "Units Sold", [Units Sold], "Operating Profit", [Operating Profi...` (full text in the .tmdl file) | Validation page: the report's own DAX value for each of the 15 checks |
| Actual | `IF ( HASONEVALUE ( _Checks[Check] ), FORMAT ( [Actual Value], SELECTEDVALUE ( _Checks[Format] ) ) )` | Validation page: that value formatted for display |
| Status | `VAR a = [Actual Value] VAR e = SELECTEDVALUE ( _Checks[Expected Value] ) VAR tol = POWER ( 10, - SELECTEDVALUE ( _Checks[Decimals] ) ) / ...` (full text in the .tmdl file) | Validation page: PASS when the DAX value matches the Python answer key |
| Checks Passed | `VAR passed = COUNTROWS ( FILTER ( VALUES ( _Checks[Check] ), [Status] = "PASS" ) ) + 0 RETURN passed & " of " & COUNTROWS ( _Checks ) & "...` (full text in the .tmdl file) | Validation page: count of passing checks (15 of 15) |

## Reconciliation

The report's Validation page recomputes 15 key figures in DAX and compares each with `reports/answer_key.txt`, which the Python audit wrote. All 15 match (screenshot: `reports/screenshots/retail-4-validation.jpg`). The Python side has its own 27 checks in `scripts/03_validate_tables.py`.

## Files

- `reports/retail_sales_audit.pbix`: open in Power BI Desktop (free).
- `reports/pbip/RetailSalesAudit/`: the same report saved as a Power BI Project (plain text), so the model (`RetailSalesAudit.SemanticModel/definition/*.tmdl`) and every visual can be read and compared in Git.
- Power Query reads the CSVs through one parameter, `DataFolder`. After cloning, set it to your own `data\processed\` folder (Transform data, then Edit parameters) and refresh.
