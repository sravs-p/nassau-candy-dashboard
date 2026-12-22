import streamlit as st
import plotly.express as px
from utils import *

st.set_page_config(page_title="Nassau Candy Profitability", layout="wide")

@st.cache_data
def get():
    return load_data("data/nassau_clean.csv")
df = get()

# ---- Sidebar filters ----
st.sidebar.header("Filters")
d_min, d_max = df["Order Date"].min(), df["Order Date"].max()
dates = st.sidebar.date_input("Date range", (d_min, d_max))
divs = st.sidebar.multiselect("Division", df["Division"].unique(), df["Division"].unique())
threshold = st.sidebar.slider("Margin threshold", 0.0, 1.0, 0.30, 0.01)
search = st.sidebar.text_input("Product search")

mask = df["Division"].isin(divs)
if len(dates) == 2:
    mask &= df["Order Date"].between(*map(pd.to_datetime, dates))
if search:
    mask &= df["Product Name"].str.contains(search, case=False)
f = df[mask]

g = add_flags(product_metrics(f), threshold)

# ---- KPI row ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"${f.Sales.sum():,.0f}")
c2.metric("Gross Profit", f"${f['Gross Profit'].sum():,.0f}")
c3.metric("Gross Margin", f"{f['Gross Profit'].sum()/f.Sales.sum():.1%}")
c4.metric("Products", g.shape[0])

# ---- Tabs ----
t1, t2, t3, t4 = st.tabs(["Product Overview", "Division Performance",
                          "Cost vs Margin", "Profit Concentration"])

with t1:
    st.subheader("Margin leaderboard")
    st.dataframe(g.sort_values("Margin", ascending=False))
    st.plotly_chart(px.bar(g.sort_values("Profit"), x="Profit", y="Product Name",
                           orientation="h", color="Division"), use_container_width=True)

with t2:
    d = f.groupby("Division", as_index=False)[["Sales", "Gross Profit"]].sum()
    st.plotly_chart(px.bar(d, x="Division", y=["Sales", "Gross Profit"], barmode="group"),
                    use_container_width=True)
    st.plotly_chart(px.box(f.assign(Margin=f["Gross Profit"]/f.Sales),
                           x="Division", y="Margin"), use_container_width=True)

with t3:
    st.plotly_chart(px.scatter(g, x="Cost", y="Sales", size="Units", color="Segment",
                               hover_name="Product Name"), use_container_width=True)
    st.dataframe(g[g.Margin < threshold])

with t4:
    p = pareto(g, "Sales")
    fig = px.bar(p, x="Product Name", y="Sales")
    fig.add_scatter(x=p["Product Name"], y=p["Cum_Pct"], yaxis="y2", name="Cumulative %")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", tickformat=".0%"))
    st.plotly_chart(fig, use_container_width=True)
    st.metric("Top-3 revenue share", f"{g.Revenue_Share.nlargest(3).sum():.1%}")
