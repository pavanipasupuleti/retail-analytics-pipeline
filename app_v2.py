import os
from html import escape
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Retail Analytics", layout="wide")
DATA = Path("data")
TABLES = ["MART_DAILY_SALES", "MART_DELIVERY_BY_STATE", "MART_CATEGORY_SALES"]
INK, MUTED, GOLD, PAPER = "#1d1b18", "#6f6a62", "#8c6a2e", "#faf8f5"
STATE_NAMES = dict(zip(
    "AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split(),
    ["Acre", "Alagoas", "Amazonas", "Amap\u00e1", "Bahia", "Cear\u00e1", "Distrito Federal",
     "Esp\u00edrito Santo", "Goi\u00e1s", "Maranh\u00e3o", "Minas Gerais", "Mato Grosso do Sul",
     "Mato Grosso", "Par\u00e1", "Para\u00edba", "Pernambuco", "Piau\u00ed", "Paran\u00e1",
     "Rio de Janeiro", "Rio Grande do Norte", "Rond\u00f4nia", "Roraima", "Rio Grande do Sul",
     "Santa Catarina", "Sergipe", "S\u00e3o Paulo", "Tocantins"]))
MONEY_SQL = """
SELECT state AS STATE,
  SUM(IFF(order_status IN ('canceled','unavailable'), 0, COALESCE(revenue, 0))) AS SALES,
  SUM(IFF(order_status IN ('canceled','unavailable'), 0, COALESCE(freight, 0))) AS FREIGHT,
  SUM(IFF(order_status IN ('canceled','unavailable'), COALESCE(revenue, 0), 0)) AS CANCELLED
FROM FCT_ORDERS GROUP BY state
"""


def full_name(code):
    return STATE_NAMES.get(code, code)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,500;1,400&family=Inter:wght@400;500;600&display=swap');
.stApp { background:#faf8f5; color:#1d1b18; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1180px; padding-top:3.5rem; padding-bottom:2rem; }
.stApp, .stApp p, .stApp label { font-family:'Inter',sans-serif; }
.serif, .stApp h1.serif, .stApp h2.serif, .stApp h3.serif {
  font-family:'Playfair Display',Georgia,serif !important; font-weight:400 !important; color:#1d1b18; }
.eyebrow { font-size:11px; letter-spacing:.28em; text-transform:uppercase; color:#8c6a2e; }

@keyframes rise { from {opacity:0; transform:translateY(28px)} to {opacity:1; transform:none} }
@keyframes slide { from {transform:translateX(0)} to {transform:translateX(-50%)} }
@keyframes grow { from {width:0} }
@keyframes line { from {width:0} to {width:90px} }
@keyframes shine { 0% {background-position:-200% 0} 100% {background-position:200% 0} }
.rise { animation:rise .9s cubic-bezier(.2,.7,.2,1) both; }

.ticker { background:#1d1b18; color:#d9c7a0; overflow:hidden; white-space:nowrap;
  font-size:11px; letter-spacing:.25em; text-transform:uppercase; padding:9px 0; }
.ticker div { display:inline-block; animation:slide 28s linear infinite; }
.ticker span { padding:0 28px; }
.mast { text-align:center; padding:26px 0 18px; border-bottom:1px solid #e6e0d6; }
.mast .name { font-size:30px; letter-spacing:.14em; text-transform:uppercase; }

.hero { display:grid; grid-template-columns:1.5fr 1fr; gap:48px; padding:56px 0 40px; align-items:center; }
.hero h1.serif { font-size:56px; line-height:1.1; margin:12px 0; padding:0; }
.rule { height:2px; background:#8c6a2e; width:90px; animation:line 1.2s .5s ease both; }
.hero p { color:#6f6a62; font-size:16px; line-height:1.8; max-width:520px; margin-top:18px; }
.feature { background:#1d1b18; color:#faf8f5; padding:34px; box-shadow:0 22px 50px rgba(29,27,24,.18);
  transition:transform .4s ease; }
.feature:hover { transform:translateY(-6px); }
.feature .big { font-family:'Playfair Display',Georgia,serif; font-size:30px; margin:6px 0 22px;
  background:linear-gradient(100deg,#faf8f5 40%,#d9b877 50%,#faf8f5 60%); background-size:200% 100%;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation:shine 6s linear infinite; }

.kpis { display:grid; grid-template-columns:repeat(4,1fr); gap:18px; padding:6px 0 30px; }
.kpi { background:#fff; border:1px solid #ece6dc; padding:26px 22px;
  transition:transform .35s ease, box-shadow .35s ease, border-color .35s ease; }
.kpi:hover { transform:translateY(-8px); box-shadow:0 18px 36px rgba(29,27,24,.10); border-color:#8c6a2e; }
.kpi .label { font-size:10px; letter-spacing:.22em; text-transform:uppercase; color:#6f6a62; }
.kpi .value { font-family:'Playfair Display',Georgia,serif; font-size:32px; margin-top:14px; white-space:nowrap; }

.head { text-align:left; padding:36px 0 8px; border-top:1px solid #e6e0d6; margin-top:20px; }
.head h2.serif { font-size:30px; margin:6px 0 0; padding:0; text-transform:uppercase; letter-spacing:.03em; }
.head p { color:#6f6a62; font-size:13px; margin:8px 0 0; }

.rows { background:#fff; border:1px solid #ece6dc; padding:8px 24px; }
.row { display:grid; grid-template-columns:60px 1fr 130px 130px 70px; gap:16px; align-items:center;
  padding:13px 0; border-bottom:1px solid #f0ebe3; font-size:13px; transition:padding .25s ease, background .25s ease; }
.row:last-child { border-bottom:0; }
.row:hover { background:#faf6ee; padding-left:10px; }
.row.th { font-size:10px; letter-spacing:.2em; text-transform:uppercase; color:#6f6a62; }
.track { height:5px; background:#f0ebe3; }
.fill { height:5px; background:#8c6a2e; animation:grow 1.4s cubic-bezier(.2,.7,.2,1) both; }
.num { text-align:right; font-variant-numeric:tabular-nums; }

.quote { background:#1d1b18; color:#faf8f5; padding:44px; margin-top:44px; }
.quote .serif { color:#faf8f5; font-size:26px; font-style:italic; line-height:1.5; margin:10px 0 0; }
.feature .eyebrow, .quote .eyebrow { color:#d9b877; }
.cards { display:grid; grid-template-columns:repeat(4,1fr); gap:18px; padding:8px 0; }
.cards.two { grid-template-columns:1fr 1fr; }
.card { background:#fff; border:1px solid #ece6dc; padding:24px; transition:transform .35s ease, border-color .35s ease; }
.card:hover { transform:translateY(-6px); border-color:#8c6a2e; }
.card h4 { font-family:'Playfair Display',Georgia,serif !important; font-weight:400; font-size:20px; margin:10px 0; padding:0; }
.card p, .card li { color:#6f6a62; font-size:13px; line-height:1.7; margin:0; }
.card .value { font-family:'Playfair Display',Georgia,serif; font-size:27px; margin:12px 0 8px; }
.card.none { background:#f3eee4; border:1px dashed #8c6a2e; }
.row.all { grid-template-columns:200px 1fr 120px 100px 100px 80px 70px; }
.foot { text-align:center; color:#6f6a62; font-size:11px; letter-spacing:.2em; text-transform:uppercase; padding:30px 0 6px; }

div[data-testid="stVegaLiteChart"] { background:#fff; border:1px solid #ece6dc;
  animation:rise 1s .2s both; }
@media (max-width:900px) {
  .cards, .cards.two { grid-template-columns:1fr; } .rows { overflow-x:auto; } .row.all { min-width:760px; }
  .hero { grid-template-columns:1fr; } .kpis { grid-template-columns:repeat(2,1fr); }
  .hero h1.serif { font-size:38px; } .row { grid-template-columns:40px 1fr 70px 60px 55px; gap:8px; }
}
@media (prefers-reduced-motion:reduce) { * { animation:none !important; transition:none !important; } }
</style>
"""

# Counts each KPI up from zero. The real value is already in the page if this does not run.
COUNT_UP = """
<script>
(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  setTimeout(() => document.querySelectorAll('[data-count]').forEach(el => {
    const end = Number(el.dataset.count), dp = Number(el.dataset.dp), sfx = el.dataset.suffix || '';
    const show = v => el.textContent = v.toLocaleString('en-US',
      {minimumFractionDigits: dp, maximumFractionDigits: dp}) + sfx;
    let t0 = null;
    const step = t => {
      t0 = t0 || t;
      const p = Math.min((t - t0) / 1400, 1);
      show(end * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }), 80);
})();
</script>
"""


@st.cache_data(ttl=3600)
def load(table):
    backup = DATA / f"{table}.csv"
    if os.getenv("USE_LOCAL") == "1" or "SNOWFLAKE_ACCOUNT" not in os.environ:
        return pd.read_csv(backup)
    import snowflake.connector
    with snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        private_key_file=os.path.expanduser("~/.snowflake/rsa_key.p8"),
        private_key_file_pwd=os.environ["SNOWFLAKE_KEY_PASSPHRASE"],
        role="RETAIL_ANALYST", warehouse="RETAIL_WH",
        database="RETAIL_DB", schema="ANALYTICS",
    ) as conn:
        query = MONEY_SQL if table == "ORDER_MONEY" else f"SELECT * FROM {table}"
        df = conn.cursor().execute(query).fetch_pandas_all()
    DATA.mkdir(exist_ok=True)
    df.to_csv(backup, index=False)
    return df


def pretty(name):
    return str(name).replace("_", " ").title()


def kpi(label, value, dp=0, suffix="", delay=0.0):
    return (f'<div class="kpi rise" style="animation-delay:{delay}s"><div class="label">{label}</div>'
            f'<div class="value" data-count="{value}" data-dp="{dp}" data-suffix="{suffix}">'
            f'{value:,.{dp}f}{suffix}</div></div>')


def heading(eyebrow, title, note):
    st.html(f'<div class="head rise"><div class="eyebrow">{eyebrow}</div>'
            f'<h2 class="serif">{title}</h2><p>{note}</p></div>')


def style(chart):
    return (chart.properties(padding={"left": 22, "right": 34, "top": 22, "bottom": 18})
            .configure(background="#ffffff", font="Inter")
            .configure_view(strokeWidth=0)
            .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor="#f0ebe3",
                            domainColor="#d8d1c5", tickColor="#d8d1c5", labelFontSize=11))


sales, delivery, cats = (load(t) for t in TABLES)
money = load("ORDER_MONEY")
for col in ["SALES", "FREIGHT", "CANCELLED"]:
    money[col] = money[col].astype(float)
sales["ORDER_DATE"] = pd.to_datetime(sales["ORDER_DATE"])
sales["REVENUE"] = sales["REVENUE"].astype(float)
cats["REVENUE"] = cats["REVENUE"].astype(float)
cats["CATEGORY"] = cats["CATEGORY"].fillna("unknown").map(pretty)
for col in ["DELIVERED_ORDERS", "LATE_ORDERS"]:
    delivery[col] = delivery[col].astype(int)
delivery["LATE_PCT"] = (100 * delivery["LATE_ORDERS"] / delivery["DELIVERED_ORDERS"].where(
    delivery["DELIVERED_ORDERS"] > 0)).fillna(0)

st.html(CSS)
ticker = "".join(f"<span>{t}</span><span>&#9670;</span>" for t in
                 ["Olist marketplace", "Snowflake warehouse", "dbt tested models",
                  "Role based access", "Streamlit"])
st.html(f'<div class="ticker"><div>{ticker * 4}</div></div>'
        '<div class="mast rise"><div class="serif name">Retail Analytics</div>'
        '<div class="eyebrow">Sales &middot; Categories &middot; Delivery</div></div>')

top_category = cats.groupby("CATEGORY")["REVENUE"].sum().idxmax()
worst = delivery.loc[delivery["LATE_PCT"].idxmax()]
st.html(
    '<div class="hero"><div class="rise"><div class="eyebrow">Brazilian e-commerce</div>'
    '<h1 class="serif">Every order<br>tells a story.</h1><div class="rule"></div>'
    '<p>From raw files to tested business tables: explore what sells, how revenue moves '
    'and where deliveries arrive late.</p></div>'
    '<div class="feature rise" style="animation-delay:.25s">'
    f'<div class="eyebrow">Top category, all states</div><div class="big">{escape(top_category)}</div>'
    '<div class="eyebrow">Highest late rate, all states</div>'
    f'<div class="big">{escape(full_name(worst["STATE"]))} &middot; {worst["LATE_PCT"]:.1f}%</div></div></div>')

states = ["All"] + sorted(sales["STATE"].dropna().unique())
left, _ = st.columns([1, 3])
state = left.selectbox("Choose a state", states,
                       format_func=lambda c: "All states" if c == "All" else f"{full_name(c)} ({c})")
if state != "All":
    sales = sales[sales["STATE"] == state]
    delivery = delivery[delivery["STATE"] == state]
    cats = cats[cats["STATE"] == state]
    money = money[money["STATE"] == state]

revenue = sales["REVENUE"].sum()
orders = int(sales["ORDERS"].sum())
delivered = delivery["DELIVERED_ORDERS"].sum()
late = 100 * delivery["LATE_ORDERS"].sum() / delivered if delivered else 0
st.html('<div class="kpis">'
        + kpi("Revenue (R$)", round(float(revenue)), delay=0.1)
        + kpi("Orders", orders, delay=0.2)
        + kpi("Avg order value (R$)", round(float(revenue / orders if orders else 0), 2), 2, delay=0.3)
        + kpi("Late deliveries", round(float(late), 1), 1, "%", delay=0.4)
        + "</div>" + COUNT_UP, unsafe_allow_javascript=True)

def card(eyebrow, value, note, extra=""):
    return (f'<div class="card {extra}"><div class="eyebrow">{eyebrow}</div>'
            f'<div class="value">{value}</div><p>{note}</p></div>')


heading("Money view", "What came in, and what we cannot know",
        "Profit and loss need cost data. This dataset does not include product costs.")
st.html('<div class="cards rise">'
        + card("Product sales", f'R$ {money["SALES"].sum():,.0f}', "Item prices, excluding cancelled and unavailable orders.")
        + card("Freight charged", f'R$ {money["FREIGHT"].sum():,.0f}', "Delivery fees on those orders. This is not profit.")
        + card("Cancelled order value", f'R$ {money["CANCELLED"].sum():,.0f}', "Items on cancelled or unavailable orders. Sales not completed.")
        + card("Profit or loss", "Not available", "No cost, fee or refund data, so it cannot be calculated honestly.", "none")
        + "</div>")

heading("Rhythm of sales", "Monthly revenue",
        "January 2017 to August 2018. Months outside this window have very little data.")
monthly = sales.set_index("ORDER_DATE")["REVENUE"].resample("MS").sum().reset_index()
monthly = monthly[monthly["ORDER_DATE"].between("2017-01-01", "2018-08-31")]
base = alt.Chart(monthly).encode(
    x=alt.X("ORDER_DATE:T", title=None, axis=alt.Axis(format="%b %Y", grid=False)),
    y=alt.Y("REVENUE:Q", title="Revenue (R$)", axis=alt.Axis(format="~s")))
tips = [alt.Tooltip("ORDER_DATE:T", title="Month", format="%B %Y"),
        alt.Tooltip("REVENUE:Q", title="Revenue (R$)", format=",.0f")]
st.altair_chart(style((
    base.mark_area(color=GOLD, opacity=0.12)
    + base.mark_line(color=GOLD, strokeWidth=2)
    + base.mark_point(color=GOLD, filled=True, size=70, stroke="#ffffff", strokeWidth=2)
      .encode(tooltip=tips)
).properties(height=330)), theme=None, width="stretch")

heading("What sells", "Top 10 categories", "Ranked by revenue. Hover a bar for the exact value.")
top = cats.groupby("CATEGORY", as_index=False)["REVENUE"].sum().nlargest(10, "REVENUE")
hover = alt.selection_point(on="pointerover", fields=["CATEGORY"], empty=True)
bars = alt.Chart(top).mark_bar(cornerRadiusEnd=4, height=18).encode(
    y=alt.Y("CATEGORY:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
    x=alt.X("REVENUE:Q", title="Revenue (R$)", axis=alt.Axis(format="~s")),
    color=alt.value(GOLD),
    opacity=alt.condition(hover, alt.value(1), alt.value(0.35)),
    tooltip=[alt.Tooltip("CATEGORY:N", title="Category"),
             alt.Tooltip("REVENUE:Q", title="Revenue (R$)", format=",.0f")],
).add_params(hover).properties(height=340)
st.altair_chart(style(bars), theme=None, width="stretch")

heading("Every state", "Revenue, orders and delivery",
        "States ordered by revenue. The bar compares revenue between states.")
table = (sales.groupby("STATE", as_index=False)[["REVENUE", "ORDERS"]].sum()
         .merge(delivery, on="STATE", how="outer").fillna(0)
         .sort_values("REVENUE", ascending=False))
if len(table):
    scale = max(float(table["REVENUE"].max()), 1)
    out = ['<div class="rows rise"><div class="row all th"><div>State</div><div></div>'
           '<div class="num">Revenue (R$)</div><div class="num">Orders</div><div class="num">Delivered</div>'
           '<div class="num">Late</div><div class="num">Late %</div></div>']
    for i, r in enumerate(table.itertuples()):
        out.append(
            f'<div class="row all"><div><b>{escape(full_name(r.STATE))}</b> ({escape(str(r.STATE))})</div>'
            f'<div class="track"><div class="fill" style="width:{100 * r.REVENUE / scale:.1f}%;'
            f'animation-delay:{i * .04:.2f}s"></div></div>'
            f'<div class="num">{r.REVENUE:,.0f}</div><div class="num">{int(r.ORDERS):,}</div>'
            f'<div class="num">{int(r.DELIVERED_ORDERS):,}</div><div class="num">{int(r.LATE_ORDERS):,}</div>'
            f'<div class="num">{r.LATE_PCT:.1f}</div></div>')
    st.html("".join(out) + "</div>")
else:
    st.info("No data for this state.")

heading("About", "Why this dashboard, and where the data comes from",
        "The story behind the numbers.")
st.html('<div class="cards two rise">'
        '<div class="card"><div class="eyebrow">Why it is used</div><h4>Answers for a business team</h4><p>'
        '<b>Sales:</b> how is revenue changing month by month?<br>'
        '<b>Products:</b> which categories earn the most?<br>'
        '<b>States:</b> where do orders and revenue come from?<br>'
        '<b>Operations:</b> where do deliveries arrive late?</p></div>'
        '<div class="card"><div class="eyebrow">The dataset</div><h4>Olist Brazilian E-Commerce</h4><p>'
        'Public, anonymised data of about 100,000 orders placed from 2016 to 2018 on several marketplaces in Brazil. '
        'Shared by Olist on Kaggle.<br><b>Used here:</b> customers, orders, order items, payments, products '
        'and category translation.<br><b>Pipeline:</b> CSV files, Snowflake, dbt, Streamlit.</p></div></div>')

st.html('<div class="quote rise"><div class="eyebrow">Next question</div>'
        f'<div class="serif">Across all states, {escape(full_name(worst["STATE"]))} has the highest late rate. '
        'Is it distance, carriers or something else? That is worth investigating.</div></div>'
        '<div class="foot">Built with Snowflake &middot; dbt &middot; Streamlit<br>Data: Olist, via Kaggle (CC BY-NC-SA 4.0)</div>')
