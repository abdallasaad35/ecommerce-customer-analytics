# Online retail | Sales, customer value and repeat purchases

[Download Power BI project](https://github.com/abdallasaad35/ecommerce-customer-analytics/archive/refs/heads/main.zip) · [SQL views](models.sql) · [Python checks](analyze.py) · [DAX](Measures.dax) · [Arabic walkthrough](Walkthrough-AR.md)

**Which buyers should the retailer prioritize, and how should it measure repeat purchases?** This analysis covers a UK online retailer selling gifts to a mix of customers, including wholesalers. The observation window contains 12 complete months from December 2010 through November 2011. This is a historical case study.

![Sales trend, RFM concentration and next-month repurchase](Overview.png)

## Power BI gallery

Select a page to see the full Power BI Desktop export. Open the project for interactive filters and scrollable tables.

### 01 · Monthly sales

Net merchandise sales reached £9.35 million across 12 complete months. The monthly breakdown separates credits from gross sales.

[![Monthly sales in Power BI](reports/page-1.png)](reports/page-1.png)

### 02 · Customer value

The 1,013 Champions accounted for 70.9% of identified gross spend. This segment uses spend as an input, so the comparison is descriptive.

[![Customer value in Power BI](reports/page-2.png)](reports/page-2.png)

### 03 · Repeat purchases

Of 3,970 buyers with a full follow-up month, 932 purchased again. November buyers are excluded from the denominator.

[![Repeat purchases in Power BI](reports/page-3.png)](reports/page-3.png)

### 04 · Product mix

The top ten products generated £762,478 in net sales. The credit rate chart highlights products worth reviewing alongside sales volume.

[![Product mix in Power BI](reports/page-4.png)](reports/page-4.png)

## Decisions to test

| Finding | Proposed action | How to evaluate it |
|---|---|---|
| 932 of 3,970 eligible buyers purchased again in the next calendar month (23.5%). | Randomize eligible first-observed buyers into a reminder group and a holdout. | Compare next-month repurchase and net sales per buyer, monitoring cancellations. |
| 1,013 of 4,293 identified buyers accounted for 70.9% of identified gross spend. Another 589 repeat buyers had been inactive for over 90 days. | Test a reactivation offer among inactive repeat buyers. Separate wholesale accounts if reliable labels become available. | Measure incremental net sales after incentives. The classification uses spend itself, so concentration is descriptive. |
| November net sales rose 34.8% over October. SKU 22423 led annual net sales at £158,859.27, with £9,618.60 in credits. | Investigate seasonal demand and credit reasons before changing inventory. | Compare against additional years and stock data. No margin or causal effect can be inferred here. |

## Explore in Power BI Desktop

Extract the ZIP and open **Storefront.pbip** in Power BI Desktop. Keep the adjacent report and semantic model folders. Select **Home → Refresh** on first open. The model embeds four aggregated snapshots and needs no SQL login. Each page has its own grain and independent filters.

1. **Sales** — 18,957 positive invoices. Gross merchandise value £9,655,544.63 less £304,597.42 of cancellation credits gives £9,350,947.21 net. The first month has no comparison. Credits are recognized on their invoice dates.
2. **Customer value** — RFM at 1 December 2011. Recency is days since last purchase, frequency counts distinct purchase invoices and monetary value sums gross purchases. Rule order: Champions (≤60 days, ≥4 orders and ≥£1,000), At risk (>90 days and ≥2 orders), Recent single (one order within 60 days), Older single and Other repeat. These are analyst-defined thresholds.
3. **Retention** — cohort = first positive purchase month observed in the sample. Count each buyer once per active month. M01 measures a purchase in the next calendar month, not necessarily within 30 days. Later months do not require consecutive activity. Denominators include only cohorts with observable follow-up. The 323 buyers first seen in November do not enter M01. Initial cohorts may include pre-existing customers.
4. **Products** — ten SKUs ranked by full-period net sales. Cards total these ten only. Product names use the most frequent positive-line label. Credit value divided by gross is not a physical return rate.

## Data quality and reproducibility

[Audit](audit.json) · [Monthly sales](outputs/Sales.csv) · [RFM segments](outputs/Segments.csv) · [Cohort counts](outputs/Cohorts.csv) · [Products](outputs/Products.csv)

- 541,909 invoice lines. Excluded 25,525 lines from partial December 2011, 2,901 outside the five-digit SKU plus optional letters pattern and 2,432 nonpositive prices, leaving 511,051 lines. The SKU rule approximates merchandise and may exclude valid items. Line amounts are rounded to pence. Monetary CSV columns are in pence.
- 123,764 retained lines lack a buyer ID. Include these in sales and products only. Positive lines drive customer behavior even when an invoice is later cancelled. These are observed purchases rather than retained orders after returns.
- Kept 4,978 repeated rows in scope because no line identifier distinguishes accidental duplicates from separate entries. Removing exact repeats changes net sales to £9,330,523.44 (−0.22%).
- On Windows with Python 3.11+, local default SQL Server, sqlcmd and bcp 18, run the following from a fresh checkout. Use a dedicated empty AbdallaRetail database. The import uses local Windows authentication and trusts the local server certificate. SQL views use CREATE OR ALTER. No personal credentials are included.

~~~powershell
python -m pip install -r requirements.txt
python prepare.py
./import.ps1
python analyze.py
python build_report.py
python overview.py
python verify.py
~~~

For a snapshot-only check, run **python verify.py** without SQL or extra dependencies. Rebuild the report in a fresh folder to avoid overwriting edits. The Python analysis checks SQL monthly totals, segment counts and spend, and all 78 observed cohort cells against independent pandas calculations.

## Attribution

Chen, D. (2015). [Online Retail](https://doi.org/10.24432/C5BW33) [Dataset]. [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include filtering, amount normalization, aggregation, segmentation and visualization. The source workbook is downloaded locally. This independent portfolio case study used AI assistance for implementation, testing and documentation.
