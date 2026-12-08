# Dashboard build guide: retail sales performance and data audit (phases 6 to 8)

This is the original plan for the report: the data model, the measures and three core pages, written so anyone can rebuild it by hand in about 3 to 4 hours. The finished report (`reports/retail_sales_audit.pbix`) follows it and adds two pages, a state drill-through and a validation page. The final model and all 20 measures are listed in `docs/06_data_model_and_dax.md`.

What makes this one different from the hundreds of public dashboards on the same dataset: they report about $900 million in sales. The file's own price and unit columns support about $120 million, and the year-over-year "growth" is new states entering the data. This report says so on the page.

## Before you build

Read these first, in order. It takes about 30 minutes, and it is what lets you explain the project in your own words.

1. `docs/01_project_brief.md`: the question, the audience and the definitions.
2. `docs/02_data_sources.md`: where the data came from and its limits.
3. `notebooks/01_profile_raw_data.ipynb`: what the raw file looks like and what is wrong with it.
4. `docs/04_data_cleaning_log.md`: the nine decisions and the reason for each.
5. `reports/validation_report.txt` and `reports/answer_key.txt`: proof the tables are sound, and the totals your report must match.

## Before you start

1. Install **Power BI Desktop** (free) from the Microsoft Store.
2. Optional but worth it: the Microsoft Learn module "Get started building with Power BI" (about 1 hour).
3. Keep `docs/03_data_dictionary.md` open while you build. It explains every column.

## Step 1. Load the five tables (10 minutes)

Home, Get data, Text/CSV. Load each file in `data/processed/`:

| Table | Rows | What it is |
|---|---|---|
| `fact_sales` | 9,648 | One row per invoice line |
| `dim_date` | 731 | One row per day, 2020 to 2021 |
| `dim_product` | 6 | Product, gender, category, product group |
| `dim_retailer` | 6 | Retailer name |
| `dim_geography` | 54 | City, state, region, and whether the state has data in both years |

In Power Query (Transform data), confirm the types: `Date` columns are Date, keys are Whole Number, `Sales Amount`, `Operating Profit` and `Sales As Reported` are Fixed Decimal, `Operating Margin` is Decimal.

## Step 2. Build the model (10 minutes)

Model view. Create four one-to-many relationships, each from the lookup table (one side) to `fact_sales` (many side), single direction:

- `dim_date[Date]` to `fact_sales[Date]`
- `dim_product[ProductKey]` to `fact_sales[ProductKey]`
- `dim_retailer[RetailerKey]` to `fact_sales[RetailerKey]`
- `dim_geography[GeoKey]` to `fact_sales[GeoKey]`

Then:

- Table tools, **Mark as date table** on `dim_date`, using `Date`.
- Select `dim_date[Month]`, Sort by column, `Month Number`. Do the same for `Day of Week` with `Day of Week Number`.
- In `dim_geography`, set the Data category of `State` to State or Province and `City` to City.
- Hide the key columns in `fact_sales` from report view.

This layout is called a star schema. Being able to say why you used one (small lookup tables filter one large fact table, measures stay simple and fast) is a common interview question.

## Step 3. Create the measures (30 minutes)

Make an empty table called `_Measures` (Home, Enter data, Load) and add these with New measure. Type them yourself; do not paste the whole block.

```DAX
Total Sales = SUM ( fact_sales[Sales Amount] )

Units Sold = SUM ( fact_sales[Units Sold] )

Operating Profit = SUM ( fact_sales[Operating Profit] )

Operating Margin % = DIVIDE ( [Operating Profit], [Total Sales] )

Avg Price per Unit = DIVIDE ( [Total Sales], [Units Sold] )

Active States =
CALCULATE ( DISTINCTCOUNT ( dim_geography[State] ), fact_sales )

Sales per Active State = DIVIDE ( [Total Sales], [Active States] )

Sales Prior Year =
CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( dim_date[Date] ) )

Sales YoY % =
DIVIDE ( [Total Sales] - [Sales Prior Year], [Sales Prior Year] )

Sales YTD = TOTALYTD ( [Total Sales], dim_date[Date] )

Same States Sales =
CALCULATE ( [Total Sales], dim_geography[In Both Years] = TRUE () )

Same States YoY % =
VAR PriorYear =
    CALCULATE ( [Same States Sales], SAMEPERIODLASTYEAR ( dim_date[Date] ) )
RETURN
    DIVIDE ( [Same States Sales] - PriorYear, PriorYear )

Share of Sales =
DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLSELECTED () ) )

Sales As Reported = SUM ( fact_sales[Sales As Reported] )

Overstatement = [Sales As Reported] - [Total Sales]

Rows Not Matching =
CALCULATE (
    COUNTROWS ( fact_sales ),
    fact_sales[Reported Matches Price x Units] = FALSE ()
)
```

Format `Total Sales`, `Operating Profit`, `Sales As Reported` and `Overstatement` as currency with no decimals, and the percent measures as percentages with one decimal.

**Check your work.** A card showing each measure with no filters should read:

| Measure | Expected |
|---|---|
| Total Sales | $120,166,650 |
| Units Sold | 2,478,861 |
| Operating Profit | $47,224,968 |
| Operating Margin % | 39.3% |
| Avg Price per Unit | $48.48 |
| Sales As Reported | $899,902,125 |
| Overstatement | $779,735,475 |
| Rows Not Matching | 3,886 |
| Active States | 50 |

If a number is off, a relationship or a data type is wrong. Totals by sales method, region, retailer, product, state, city and year are in `reports/answer_key.txt`.

## Step 4. Build three pages (2 hours)

Keep one idea per page and a title on every chart that states the finding, not the field names.

### Page 1. Overview

- Cards across the top: Total Sales, Operating Profit, Operating Margin %, Units Sold, Active States.
- Line chart: Total Sales by `Year Month`, with Active States as a second line on the secondary axis. This is the chart that shows growth tracking coverage.
- Bar chart: Total Sales by Region.
- Donut or bar: Total Sales by Sales Method.
- Slicers: Year, Region, Retailer, Sales Method.

### Page 2. Products and retailers

- Matrix: Retailer on rows, Product Group and Category on columns, values Total Sales and Operating Margin %. Add conditional formatting (data bars on sales, color scale on margin).
- Scatter: one dot per Product, x = Total Sales, y = Operating Margin %, size = Units Sold. Shows which products are large but thin.
- Filled map or shape map: Total Sales by State.
- Top N: a bar chart of the top 10 cities by Total Sales (Filters pane, Top N on City by Total Sales).
- Add a drill-through page or a tooltip page for a single state if time allows.

### Page 3. Data quality

This page is what an interviewer will remember.

- Cards: Sales As Reported, Total Sales, Overstatement, Rows Not Matching.
- Clustered bar: Sales As Reported and Total Sales side by side, by Sales Method. In-store falls from the largest channel to the smallest.
- Column chart: Active States by `Year Month`.
- Two cards filtered to Year 2021: Sales YoY % and Same States YoY %. Expected: +295.8% for all states and +27.7% for the 5 states with data in both years.
- Beside them, a text box: "Limited to the same state and calendar month, the change is -55%. Growth swings from +296% to -55% depending on what is compared, so this report does not present a growth figure."
- A text box with three sentences: what was wrong with Total Sales, what you chose to do, and what you would ask the data owner.

## Step 5. Finish and share (30 minutes)

1. Add a title, a consistent color for each sales method, and check every chart reads correctly with a slicer applied.
2. Save as `reports/retail_sales_audit.pbix`.
3. Export to PDF (File, Export) into `reports/` and take one screenshot per page into `reports/screenshots/`.
4. Write the Findings section of `README.md`: three to five sentences on what the report shows, and set phases 6 to 8 to Done in the status table.
5. Put the whole project folder in a public GitHub repository. The `.gitignore` already keeps the source file out, because it belongs to its publisher.
6. Publishing to the Power BI web service needs a work or school account, not a personal Gmail address. If your university account still signs in at app.powerbi.com, publish there and use "Publish to web" for a public link. If it does not, the GitHub repository with screenshots is enough.

## The same tables in Tableau

The five CSVs load into Tableau Public the same way (relate the four lookup tables to `fact_sales` on the same keys). Building page 1 there and publishing it to public.tableau.com gives a live link, which Power BI cannot give you without a work or school account.

## What you can say afterward

Only after you have built it. Fill in your own numbers.

- Resume skill line: Power BI (data modeling, DAX, Power Query).
- Bullet: "Built a three-page Power BI sales report on 9,648 retail invoices, modeling a star schema with 16 DAX measures, and found that the source file overstated total sales more than sevenfold ($900 million reported against $120 million supported by price and units)."
- Interview story: "Before building anything I profiled the raw file and recomputed sales from price times units. They did not match on 3,886 rows, all in-store rows among them, which reversed the ranking of sales channels. I rebuilt the totals, kept the reported figure for comparison, logged each cleaning decision with its reason, and put the discrepancy on its own page."
- Process story: "I work in phases: brief, data sources, profiling, a cleaning log, automated validation, and only then the model and the report. The validation step has 27 checks that tie the tables back to the source file."
