# Data dictionary

## Raw file: `data/raw/Adidas US Sales Datasets.xlsx`

| Column | Type | Meaning | Notes from the profile |
|---|---|---|---|
| Retailer | Text | Retailer name | 6 values |
| Retailer ID | Whole number | Meant to identify the retailer | 4 values shared among 6 retailers. Not used. |
| Invoice Date | Date | Date of the invoice | 2020-01-01 to 2021-12-31 |
| Region | Text | US region | 5 values |
| State | Text | US state | 50 values |
| City | Text | City | 52 names, 54 city and state pairs |
| Product | Text | Product line | 6 values, such as "Men's Street Footwear" |
| Price per Unit | Decimal | Selling price in dollars | 7 to 110 |
| Units Sold | Whole number | Units on the invoice line | 0 to 1,275. Four rows are 0. |
| Total Sales | Decimal | Reported sales in dollars | Ten times price x units on 3,886 rows |
| Operating Profit | Decimal | Reported operating profit | Always Total Sales x Operating Margin, so it carries the same error |
| Operating Margin | Decimal | Operating profit as a share of sales | 0.10 to 0.80 |
| Sales Method | Text | In-store, Outlet or Online | 3 values |

## Processed tables: `data/processed/`

A star schema. `fact_sales` is the fact table, and each of the other four filters it through one key.

### fact_sales (9,648 rows, one per invoice line)

| Column | Type | Meaning |
|---|---|---|
| SaleID | Whole number | Row identifier created in cleaning |
| Date | Date | Invoice date. Joins to `dim_date[Date]`. |
| RetailerKey | Whole number | Joins to `dim_retailer` |
| ProductKey | Whole number | Joins to `dim_product` |
| GeoKey | Whole number | Joins to `dim_geography` |
| Sales Method | Text | In-store, Outlet or Online |
| Price per Unit | Decimal | From the source, unchanged |
| Units Sold | Whole number | From the source, unchanged |
| Sales Amount | Decimal | Price per Unit x Units Sold (decision C1). The sales figure the report uses. |
| Operating Margin | Decimal | From the source, unchanged |
| Operating Profit | Decimal | Sales Amount x Operating Margin (decision C2) |
| Sales As Reported | Decimal | The source's Total Sales, kept for comparison only |
| Reported Matches Price x Units | True/False | False on the 3,886 rows where the source's Total Sales is ten times Sales Amount |

### dim_date (731 rows, one per day)

`Date`, `Year`, `Quarter`, `Month Number`, `Month`, `Year Month`, `Day of Week`, `Day of Week Number`. Every day of 2020 and 2021 is present, including days with no invoices.

### dim_product (6 rows)

`ProductKey`, `Product`, `Gender` (Men, Women), `Category` (Apparel, Athletic Footwear, Street Footwear), `Product Group` (Apparel, Footwear).

### dim_retailer (6 rows)

`RetailerKey`, `Retailer`.

### dim_geography (54 rows, one per city and state)

`GeoKey`, `City`, `State`, `Region`, `In Both Years` (True for the 5 states with invoices in both 2020 and 2021: California, Florida, New York, Pennsylvania, Texas).
