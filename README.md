# E-commerce Analytics Pipeline (Snowflake, dbt, Streamlit)

Sales and delivery analysis of the Olist Brazilian e-commerce dataset.

## Architecture
CSV -> Snowflake stage -> RAW -> dbt staging (CLEAN) -> marts (ANALYTICS) -> Streamlit

## What I built
- Bulk loading with COPY INTO
- 5 staging views and 5 mart tables in dbt, with 9 data tests
- Analyst role and masking of customer ID and zip code in dim_customers
- Stream, Task, Time Travel and cloning exercises in Snowflake
- Streamlit dashboard

## Run the dashboard
    pip install -r requirements.txt
    streamlit run app_v2.py

The public version reads saved summary files, not a live Snowflake connection.
The dataset has no cost data, so profit is not reported.

## Data
Olist Brazilian E-Commerce Public Dataset (Kaggle), CC BY-NC-SA 4.0.
