# E-commerce Data Pipeline and Analytics Dashboard

ELT pipeline for ~100K marketplace orders: Airflow → PostgreSQL → dbt star schema → Power BI (+ S3/Athena on AWS).

🚧 In progress: EC-1 (data profiling) complete.

**Data:** [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0). Download the 9 CSVs into `data/raw/`.