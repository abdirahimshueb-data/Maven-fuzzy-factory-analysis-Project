# E-commerce Sales Performance and Customer Behaviour Analysis
**AnalystLab Africa Experience Lab | Week 2 | Track 1: Data Analytics | Maven Fuzzy Factory**

Analysis of three years of e-commerce data (Mar 2012 - Mar 2015) for Maven Fuzzy Factory: sales, website traffic, product performance and refunds. Tools: Python (data preparation), SQL (MySQL / PostgreSQL), Power BI.

## Headline results
| Metric | Value |
|---|---|
| Unique orders | 32,313 |
| Revenue (gross) | $1,938,509.75 (net of refunds $1,853,171.06) |
| Average order value | $59.99 |
| Website sessions | 472,871 |
| Session-to-order conversion | 6.83% |
| Refunds | 1,731 items / $85,338.69 |
| Best / lowest full month | Dec 2014 ($144,823) / Apr 2012 ($4,949) |
| Top product | The Original Mr. Fuzzy - 62.5% of revenue |
| Top source / device | gsearch 66.8% of sessions / desktop 69.2% |

![Dashboard](images/00_dashboard_preview.png)

## Key insights
1. Revenue grew 174% in 2014; Nov-Dec produce about a quarter of annual revenue.
2. Mobile converts at 3.09% vs 8.50% on desktop - the biggest opportunity.
3. 67% of sessions come from Google search; the socialbook pilot converts at only 1.08%.
4. Mr. Fuzzy drives revenue, but Panda and Love Bear earn higher margins.
5. Multi-item orders are worth 75% more ($89.25 vs $50.82).
6. Refunds concentrate on Panda (6.04%) and Mr. Fuzzy (5.11%), with a spike in Sep 2014.
7. 38% of visitors who reach billing do not complete the order.

Full write-up: [`docs/Maven_Fuzzy_Factory_Analytical_Report.pdf`](docs/Maven_Fuzzy_Factory_Analytical_Report.pdf)

## Repository structure
```
data/cleaned/   cleaned CSVs (ISO dates, derived columns)
scripts/        clean_data.py, run_sql_verify.py, make_charts.py, build_report.py
sql/            01_schema_and_load.sql, 02_business_analysis.sql (Task 2 Q1-10), 03_extended_analysis.sql
powerbi/        Power Query M, DAX measures, build guide, MavenFuzzyFactory_Dashboard.pbix
results/        output of every SQL query (csv)
images/         charts and dashboard layout
docs/           report (PDF), data quality log, insights, social posts, video script
```

## How to reproduce
1. Put the 7 raw files in a folder `raw/` (not included in this repository).
2. `pip install pandas duckdb matplotlib reportlab`
3. `python scripts/clean_data.py --raw raw --out data/cleaned`
4. MySQL: run `sql/01_schema_and_load.sql`, then `sql/02_business_analysis.sql`. Or without a database: `python scripts/run_sql_verify.py`.
5. Open Power BI and follow `powerbi/03_build_guide.md`.

## Data quality note
`website_pageviews.csv` is truncated at Excel's row limit (1,048,575 rows, ends 16 Jan 2015, 89.2% of sessions). Headline KPIs do not use it; the funnel analysis does and is labelled accordingly. Details in `docs/data_quality_log.md`.

---
Submitted as part of the AnalystLab Africa Experience Lab Internship. #AnalystLabAfrica
