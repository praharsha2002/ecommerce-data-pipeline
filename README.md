# E-commerce Data Pipeline and Analytics Dashboard

![CI](https://github.com/praharsha2002/ecommerce-data-pipeline/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-1B2A41)
![Airflow](https://img.shields.io/badge/Airflow-3-2A7F8E)
![dbt](https://img.shields.io/badge/dbt-1.11-2A7F8E)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-1B2A41)
![AWS](https://img.shields.io/badge/AWS-S3%20%7C%20Glue%20%7C%20Athena-2A7F8E)
![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-1B2A41)

An end-to-end ELT pipeline for **99,441 real marketplace orders** (Olist, Brazil, 2016–2018):
Airflow loads the data into PostgreSQL, dbt builds a tested star schema, SQL and Power BI answer
business questions, and an AWS data lake (S3 + Athena) serves the same data at low cost.
GitHub Actions rebuilds and tests the whole pipeline on every push.

**The question behind it:** a marketplace operations lead wants to know where revenue comes from,
why customers leave bad reviews, and what to fix first. *(The stakeholder is hypothetical; the data is real.)*

---

## Key findings

| Finding | Evidence |
|---|---|
| **Late delivery is the main driver of bad reviews** | Average review 2.27★ when late vs 4.29★ on time. The 1-star share rises from 6.6% to 70.6% as delays grow, and late orders cause about 37% of all 1-star reviews, though only 6.8% of orders are late. |
| **Lateness spikes after demand peaks** | Late rate reached about 12% after Black Friday 2017 and about 19% in Feb–Mar 2018. |
| **Delivery problems are regional** | Alagoas: 21.4% of orders late, 3× the national rate. |
| **Growth is strong, retention is weak** | Revenue grew 8× through 2017 (Black Friday month +53.3%). Only 3.1% of customers order twice, and about 2.2% after removing same-day split orders. Median time to a second order: 28 days. |
| **Revenue is concentrated** | 8 product categories make up 50% of R$15.7M revenue (AOV R$160.23). |

### Recommendations
1. **Add carrier capacity before known peaks** (November, February–March). Lateness follows demand spikes.
2. **Fix the worst regions first.** Start with Alagoas and the Northeast, where late rates are 3× normal.
3. **Warn customers proactively when an order will be late.** Lateness is the biggest controllable cause of 1-star reviews.
4. **Invest in the first-order experience.** With ~2% true repeat customers, a bad first delivery rarely gets a second chance.

![Dashboard overview](docs/dashboard_overview.png)
![Delivery dashboard](docs/dashboard_delivery.png)

Full dashboard: [docs/dashboard.pdf](docs/dashboard.pdf)

---

## Architecture

```mermaid
flowchart LR
    A["Olist CSVs<br/>9 tables"] --> B["Airflow 3<br/>incremental loads"]
    B --> C[("PostgreSQL 17<br/>raw")]
    C --> D["dbt staging<br/>8 views"]
    D --> E[("dbt marts<br/>star schema")]
    E --> F["Power BI<br/>dashboard"]
    E --> G["SQL analysis<br/>6 questions"]
    A --> H["S3 data lake<br/>Parquet"]
    H --> I["Glue Catalog<br/>+ Athena"]
    J["GitHub Actions CI"] -.-> D
    classDef navy fill:#1B2A41,stroke:#1B2A41,color:#ffffff
    classDef teal fill:#2A7F8E,stroke:#2A7F8E,color:#ffffff
    classDef light fill:#9FC9CF,stroke:#2A7F8E,color:#1B2A41
    class A,B,H,I,J light
    class C,E navy
    class D,F,G teal
```

| Layer | What it does | Key techniques |
|---|---|---|
| **Ingestion** (Airflow 3, Docker Compose) | Loads orders month by month (26-month backfill) and reference tables weekly | Idempotent delete-and-reload per batch in one transaction, COPY bulk loads, audit columns, a load-audit table |
| **Transformation** (dbt) | 8 staging views → 6 mart tables (2 facts, 4 dimensions) | Star schema at clear grains, fan-out-safe joins, custom schema macro |
| **Testing** (dbt) | 60 data tests | Generic, custom generic (`unique_combination`) and reconciliation tests that prove marts match staging |
| **Analysis** (SQL) | 6 business questions | CTEs and window functions: LAG, moving averages, running totals, RANK, NTILE, percentiles |
| **BI** (Power BI) | Interactive dashboard | Import mode, date table, DAX measures (CALCULATE, DATEADD, DIVIDE), custom theme |
| **Data lake** (AWS) | Raw + curated zones on S3 | Parquet, Hive partitioning by year, Glue crawler, Athena SQL |
| **CI and monitoring** | Every push rebuilds and tests the pipeline | GitHub Actions + Postgres service, a reproducible 1,000-order sample, error/warn severities, source freshness |

### dbt lineage
![dbt lineage](docs/lineage_full.png)

---

## Engineering results

| Metric | Result |
|---|---|
| dbt build | 14 models + 60 tests, 0 errors |
| CI run on every push | ~1 minute, from an empty database to tested marts |
| Parquet vs CSV storage | 57.7 MB vs 126.2 MB (**54% smaller**) |
| Athena data scanned, same query | CSV 16.84 MB vs Parquet 17.96 KB (**over 900× less**) |
| Partition pruning | 3.21 MB → 1.75 MB scanned by filtering on `purchase_year` |
| Reconciliation | All 9 tables match between the warehouse and the lake |

**Same query on raw CSV (16.84 MB scanned):**

![Athena on CSV](docs/athena_csv_scan.png)

**Same query on partitioned Parquet (17.96 KB scanned):**

![Athena on Parquet](docs/athena_parquet_scan.png)

### Data quality monitors
| Check | Severity | Full-data result |
|---|---|---|
| Purchases dated in the future | error | 0 |
| "Delivered" orders with no delivery date | warn | 8 orders (source-system bug, tracked) |
| Payment ≠ items + freight (> R$1) | warn above 1,000 rows | 1,021 orders (~1%, likely instalment interest) |
| Raw orders freshness | warn 7 days / error 30 days | PASS |

### Data issues found while profiling
- `customer_id` is per order. Real customers are `customer_unique_id` (96,096 of them). Using the wrong one hides repeat purchasing entirely.
- 814 duplicate `review_id`s, 610 products with no category, 26% duplicate geolocation rows. Each one is handled in staging.

Details: [reports/data_profile.md](reports/data_profile.md) · [docs/data_dictionary.md](docs/data_dictionary.md) · [docs/business_questions.md](docs/business_questions.md)

---

## Project structure

```
dags/                 Airflow DAGs (monthly orders, weekly reference tables)
olist_dbt/            dbt project: staging, marts, tests, macros
sql/analysis/         6 business-question queries
sql/athena/           Athena DDL and queries (results in comments)
src/                  Profiling, analysis runner, lake builder, CI sample + loader
powerbi/              Dashboard (.pbix) and theme
ci/sample_data/       1,000-order fixture used by CI
.github/workflows/    GitHub Actions pipeline
docs/, reports/       Screenshots, lineage, profile, analysis results
```

## Run it locally

1. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (9 CSVs) into `data/raw/`.
2. Copy `.env.example` to `.env` and set your own passwords.
3. Start the platform: `docker compose up -d` (Airflow + two PostgreSQL 17 containers).
4. Open the Airflow UI at `localhost:8080`: `ec3_load_orders` backfills 26 months, and `ec3_load_reference` loads the lookup tables.
5. Load `.env` into your shell, then build and test the models: `cd olist_dbt` → `dbt build`.
6. Optional: `python src/run_analysis.py` (SQL answers) · `python src/build_lake.py` (Parquet lake for S3).

**Data:** [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0.