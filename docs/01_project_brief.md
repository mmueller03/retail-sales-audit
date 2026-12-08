# Project brief

## Background

A sales director for a sportswear brand sells through six US retailers and three channels (in-store, outlet, online). They want one report that shows where sales and profit come from. The data arrives as a single spreadsheet from an outside source, with no documentation, so the first job is to find out whether its numbers hold together.

## Audience

A sales director and a finance partner. They know the business and do not know the data. They need totals they can repeat in a meeting, and a plain statement of anything in the file that should not be relied on.

## Questions the report must answer

1. How much was sold, at what margin, and through which channels?
2. Which products and retailers earn the most, and which are large but low margin?
3. Which regions, states and cities matter most?
4. Can the file's own totals and its year-over-year growth be trusted?

## Scope

| In scope | Out of scope |
|---|---|
| All 9,648 invoice lines, January 2020 to December 2021 | Any period outside the file |
| Sales, units, price, operating profit and margin | Costs below operating profit, inventory, returns |
| Six retailers, six product lines, three sales methods, 50 states | Individual stores and customers (not in the data) |
| An audit of the file's internal consistency | Checking the figures against Adidas's published results |

## Definitions agreed before building

| Term | Definition |
|---|---|
| Sales | Price per unit times units sold, calculated per invoice line |
| Sales as reported | The file's own Total Sales column, shown only for comparison |
| Operating profit | Sales times the operating margin on the invoice line |
| Operating margin | Operating profit divided by sales, calculated from totals, never averaged across rows |
| Active states | The number of states with at least one invoice in the period shown |

## Success criteria

- Every number in the report matches `reports/answer_key.txt`.
- A reader can answer each of the four questions in under a minute from the relevant page.
- Every problem found in the data is shown on the report with the decision taken, not hidden.

## Deliverables

A three-page Power BI report, a PDF export, this repository with reproducible data preparation, and a short written summary of findings.

## Risks and assumptions

- The dataset is a public teaching dataset. It is not an official Adidas record, and where its numbers came from is not documented.
- With no data owner to ask, the choice between "price times units" and "Total Sales" is a judgment. The reasoning is in the cleaning log, and both figures stay in the model.
- Coverage is uneven across time, so the report avoids growth claims.
