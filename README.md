# E-commerce Data Pipeline and Analytics Dashboard
![CI](https://github.com/praharsha2002/ecommerce-data-pipeline/actions/workflows/ci.yml/badge.svg)

ELT pipeline for ~100K marketplace orders: Airflow → PostgreSQL → dbt star schema → Power BI (+ S3/Athena on AWS).

🚧 In progress: EC-1 to EC-9 complete (profiling, Docker + Airflow ingestion, dbt staging and star schema, analytics SQL, Power BI dashboard, AWS data lake, CI and data quality). README case study coming in EC-10.

**Data:** [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0). Download the 9 CSVs into `data/raw/`.