"""Step 3. Validate the processed tables, then write the answer key.

Run:  python scripts/03_validate_tables.py
Tests the tables Power BI will load (data/processed/) against the untouched source file (data/raw/).
Writes reports/validation_report.txt and reports/answer_key.txt. Exits with an error if any check fails.
"""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT / "data" / "raw" / "Adidas US Sales Datasets.xlsx"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"


class Report:
    """Print lines to the screen and keep them, so the step leaves a written record in reports/."""
    def __init__(self):
        self.lines = []
    def say(self, text=""):
        self.lines.append(str(text)); print(text)
    def save(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        print(f"\nSaved {path.relative_to(ROOT)}")


def read_raw():
    """Read the source file. Some copies have blank rows and a blank column around the header, so find the header row."""
    grid = pd.read_excel(RAW_FILE, header=None)
    header_row = grid.index[grid.apply(lambda row: row.astype(str).str.strip().eq("Retailer ID").any(), axis=1)][0]
    raw = pd.read_excel(RAW_FILE, header=header_row).dropna(axis=1, how="all")
    raw.columns = [str(c).strip() for c in raw.columns]
    return raw


t = {n: pd.read_csv(PROCESSED_DIR / f"{n}.csv") for n in ["fact_sales", "dim_date", "dim_product", "dim_retailer", "dim_geography"]}
f, raw = t["fact_sales"], read_raw()
r, failures = Report(), 0

def check(name, passed, detail=""):
    global failures
    failures += 0 if passed else 1
    r.say(f"   [{'PASS' if passed else 'FAIL'}] {name}" + (f" ({detail})" if detail else ""))

r.say("VALIDATION REPORT\n")
r.say("1. Reconcile to the source")
check("Fact table row count equals the source row count", len(f) == len(raw), f"{len(f):,} rows")
check("Units sold equal the source total", f["Units Sold"].sum() == raw["Units Sold"].sum(), f"{f['Units Sold'].sum():,}")
raw_sales = (raw["Price per Unit"] * raw["Units Sold"]).sum()
check("Sales Amount equals price x units summed over the source", abs(f["Sales Amount"].sum() - raw_sales) < 0.01, f"${raw_sales:,.0f}")
check("Sales As Reported equals the source Total Sales column", abs(f["Sales As Reported"].sum() - raw["Total Sales"].sum()) < 0.01, f"${raw['Total Sales'].sum():,.0f}")

r.say("\n2. Keys")
check("SaleID is unique", f["SaleID"].is_unique)
for dim, key in [("dim_product", "ProductKey"), ("dim_retailer", "RetailerKey"), ("dim_geography", "GeoKey"), ("dim_date", "Date")]:
    check(f"{dim}[{key}] is unique", t[dim][key].is_unique)
    check(f"Every fact row finds its {key} in {dim}", f[key].isin(t[dim][key]).all())
check("Each retailer name appears once in dim_retailer", t["dim_retailer"]["Retailer"].is_unique)
check("Each city and state pair appears once in dim_geography", not t["dim_geography"].duplicated(["City", "State"]).any())

r.say("\n3. Values")
check("No blank cells in the fact table", not f.isna().any().any())
check("Sales Amount equals Price per Unit x Units Sold on every row", ((f["Price per Unit"] * f["Units Sold"] - f["Sales Amount"]).abs() < 0.005).all())
check("Operating Profit equals Sales Amount x Operating Margin on every row", ((f["Sales Amount"] * f["Operating Margin"] - f["Operating Profit"]).abs() < 0.01).all())
check("Price is positive and units are never negative", (f["Price per Unit"] > 0).all() and (f["Units Sold"] >= 0).all())
check("Operating Margin is between 0 and 1", f["Operating Margin"].between(0, 1).all())
ratio = (f["Sales As Reported"] / f["Sales Amount"]).round(2)
flagged = ~f["Reported Matches Price x Units"]
check("Every flagged row is reported at exactly 10 times price x units", ratio[flagged].eq(10).all(), f"{int(flagged.sum()):,} rows flagged")
check("Every unflagged row matches, or has zero units", (ratio[~flagged].eq(1) | f.loc[~flagged, "Units Sold"].eq(0)).all())
check("Sales Method holds only In-store, Online and Outlet", set(f["Sales Method"]) == {"In-store", "Online", "Outlet"})

r.say("\n4. Coverage")
check("Every invoice date falls inside the date table", pd.to_datetime(f["Date"]).between(t["dim_date"]["Date"].min(), t["dim_date"]["Date"].max()).all())
check("The date table has no gaps", len(t["dim_date"]) == (pd.to_datetime(t["dim_date"]["Date"]).max() - pd.to_datetime(t["dim_date"]["Date"]).min()).days + 1, f"{len(t['dim_date'])} days")
full = f.merge(t["dim_product"], on="ProductKey").merge(t["dim_retailer"], on="RetailerKey").merge(t["dim_geography"], on="GeoKey")
check("Joining all four lookup tables keeps the row count", len(full) == len(f))
year, month = pd.to_datetime(full["Date"]).dt.year, pd.to_datetime(full["Date"]).dt.month
years_by_state = full.groupby("State")["Date"].agg(lambda d: pd.to_datetime(d).dt.year.nunique())
both_years = set(years_by_state[years_by_state == 2].index)
check("The 'In Both Years' flag matches the states with invoices in 2020 and 2021", set(t["dim_geography"].loc[t["dim_geography"]["In Both Years"], "State"]) == both_years, f"{len(both_years)} states")
r.say(f"\n{'ALL CHECKS PASSED' if failures == 0 else str(failures) + ' CHECK(S) FAILED'}")
r.save(REPORTS_DIR / "validation_report.txt")
if failures:
    sys.exit(1)

# ---- answer key: totals to check the finished dashboard against ----
a = Report()
money, pct = "${:,.0f}".format, "{:.1%}".format
a.say("ANSWER KEY"); a.say(f"Period: {f['Date'].min()} to {f['Date'].max()}\n")
sales, profit, units = f["Sales Amount"].sum(), f["Operating Profit"].sum(), f["Units Sold"].sum()
a.say("Card totals with no filters")
a.say(pd.Series({"Total Sales": money(sales), "Units Sold": f"{units:,}", "Operating Profit": money(profit), "Operating Margin %": pct(profit / sales),
                 "Avg Price per Unit": f"${sales / units:.2f}", "Sales As Reported": money(f["Sales As Reported"].sum()),
                 "Overstatement": money(f["Sales As Reported"].sum() - sales), "Rows Not Matching": f"{int(flagged.sum()):,}",
                 "Active States": full["State"].nunique()}).to_string()); a.say()
for col in ["Sales Method", "Region", "Retailer", "Product"]:
    g = full.groupby(col).agg(Sales=("Sales Amount", "sum"), Profit=("Operating Profit", "sum"), Reported=("Sales As Reported", "sum"))
    g["Margin"] = g["Profit"] / g["Sales"]; g["Share of sales"] = g["Sales"] / g["Sales"].sum()
    a.say(f"By {col.lower()}")
    a.say(g.sort_values("Sales", ascending=False).to_string(formatters={"Sales": money, "Profit": money, "Reported": money, "Margin": pct, "Share of sales": pct})); a.say()
a.say("Top 10 states by sales"); a.say(full.groupby("State")["Sales Amount"].sum().nlargest(10).map(money).to_string()); a.say()
a.say("Top 10 cities by sales"); a.say(full.groupby(["City", "State"])["Sales Amount"].sum().nlargest(10).map(money).to_string()); a.say()
by_year = full.groupby(year).agg(Rows=("SaleID", "size"), States=("State", "nunique"), Sales=("Sales Amount", "sum"))
by_year["Sales per Active State"] = by_year["Sales"] / by_year["States"]
a.say("By year"); a.say(by_year.to_string(formatters={"Sales": money, "Sales per Active State": money})); a.say()

def growth(keys):
    """Sales in 2021 against 2020, counting only the groups that have invoices in both years."""
    cells = full.groupby(keys + [year])["Sales Amount"].sum().unstack().dropna()
    return len(cells), cells[2021].sum() / cells[2020].sum() - 1
a.say("Growth from 2020 to 2021 depends on what is compared, so the report presents none of these as a finding")
a.say(f"   Sales YoY %, all rows:                              {by_year.loc[2021, 'Sales'] / by_year.loc[2020, 'Sales'] - 1:+.1%}")
for label, keys in [("Same States YoY %, states in both years:", ["State"]), ("Same state and calendar month (text box only):", ["State", month]),
                    ("Same state, month and retailer (text box only):", ["State", month, "Retailer"])]:
    n, g = growth(keys)
    a.say(f"   {label:<52}{g:+.1%}   ({n} comparable groups)")
a.save(REPORTS_DIR / "answer_key.txt")
