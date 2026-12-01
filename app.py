import os
from pathlib import Path
import pandas as pd
import streamlit as st
import snowflake.connector

st.set_page_config(page_title="Retail Analytics", layout="wide")
DATA = Path("data")
TABLES = ["MART_DAILY_SALES", "MART_DELIVERY_BY_STATE", "MART_CATEGORY_SALES"]


@st.cache_data(ttl=3600)
def load(table):
    backup = DATA / f"{table}.csv"
    if os.getenv("USE_LOCAL") == "1":
        return pd.read_csv(backup)
    with snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        private_key_file=os.path.expanduser("~/.snowflake/rsa_key.p8"),
        private_key_file_pwd=os.environ["SNOWFLAKE_KEY_PASSPHRASE"],
        role="RETAIL_ANALYST", warehouse="RETAIL_WH",
        database="RETAIL_DB", schema="ANALYTICS",
    ) as conn:
        df = conn.cursor().execute(f"SELECT * FROM {table}").fetch_pandas_all()
    DATA.mkdir(exist_ok=True)
    df.to_csv(backup, index=False)
    return df


sales, delivery, cats = (load(t) for t in TABLES)
sales["ORDER_DATE"] = pd.to_datetime(sales["ORDER_DATE"])

st.title("E-commerce Analytics")
state = st.sidebar.selectbox("State", ["All"] + sorted(sales["STATE"].unique()))
if state != "All":
    sales = sales[sales["STATE"] == state]
    delivery = delivery[delivery["STATE"] == state]
    cats = cats[cats["STATE"] == state]

revenue = sales["REVENUE"].astype(float).sum()
orders = int(sales["ORDERS"].sum())
delivered = delivery["DELIVERED_ORDERS"].sum()
late = 100 * delivery["LATE_ORDERS"].sum() / delivered if delivered else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue (R$)", f"{revenue:,.0f}")
c2.metric("Orders", f"{orders:,}")
c3.metric("Avg order value", f"{revenue / orders if orders else 0:,.2f}")
c4.metric("Late deliveries", f"{late:.1f}%")

st.subheader("Monthly revenue")
monthly = sales.assign(REVENUE=sales["REVENUE"].astype(float))
st.line_chart(monthly.set_index("ORDER_DATE")["REVENUE"].resample("MS").sum())

st.subheader("Top 10 categories")
top = cats.assign(REVENUE=cats["REVENUE"].astype(float))
st.bar_chart(top.groupby("CATEGORY")["REVENUE"].sum().nlargest(10))

st.subheader("Delivery performance")
st.dataframe(delivery.sort_values("LATE_ORDERS", ascending=False), hide_index=True)
