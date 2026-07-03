"""
Sales Performance & Customer Sentiment Dashboard
--------------------------------------------------
Built with Streamlit + Plotly + TextBlob.

Run with:  streamlit run app.py
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from textblob import TextBlob
from pathlib import Path

# ----------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Sales & Sentiment Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path("data")
SALES_FILE = DATA_DIR / "sales_data.csv"
REVIEWS_FILE = DATA_DIR / "customer_reviews.csv"


# ----------------------------------------------------------------------
# DATA LOADING
# ----------------------------------------------------------------------
@st.cache_data
def load_sales(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    return df


@st.cache_data
def load_reviews(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    return df


@st.cache_data
def score_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    """Adds polarity / subjectivity / label columns using TextBlob."""
    df = df.copy()
    polarities, subjectivities = [], []
    for text in df["review_text"]:
        blob = TextBlob(str(text))
        polarities.append(blob.sentiment.polarity)
        subjectivities.append(blob.sentiment.subjectivity)
    df["polarity"] = polarities
    df["subjectivity"] = subjectivities

    def label(p):
        if p > 0.1:
            return "Positive"
        elif p < -0.1:
            return "Negative"
        return "Neutral"

    df["sentiment"] = df["polarity"].apply(label)
    return df


# ----------------------------------------------------------------------
# SIDEBAR - DATA SOURCE + FILTERS
# ----------------------------------------------------------------------
st.sidebar.title("📊 Dashboard Controls")

st.sidebar.markdown("### Data Source")
uploaded_sales = st.sidebar.file_uploader("Upload sales CSV (optional)", type="csv", key="sales_upl")
uploaded_reviews = st.sidebar.file_uploader("Upload reviews CSV (optional)", type="csv", key="rev_upl")

if uploaded_sales is not None:
    sales_df = pd.read_csv(uploaded_sales, parse_dates=["date"])
elif SALES_FILE.exists():
    sales_df = load_sales(SALES_FILE)
else:
    st.error("No sales data found. Run `python generate_data.py` first, or upload a CSV.")
    st.stop()

if uploaded_reviews is not None:
    reviews_raw = pd.read_csv(uploaded_reviews, parse_dates=["date"])
elif REVIEWS_FILE.exists():
    reviews_raw = load_reviews(REVIEWS_FILE)
else:
    st.error("No reviews data found. Run `python generate_data.py` first, or upload a CSV.")
    st.stop()

reviews_df = score_sentiment(reviews_raw)

st.sidebar.markdown("### Filters")

min_date, max_date = sales_df["date"].min(), sales_df["date"].max()
date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)
if len(date_range) == 2:
    start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start_d, end_d = min_date, max_date

region_opts = sorted(sales_df["region"].unique())
regions_sel = st.sidebar.multiselect("Region", region_opts, default=region_opts)

category_opts = sorted(sales_df["category"].unique())
category_sel = st.sidebar.multiselect("Category", category_opts, default=category_opts)

product_opts = sorted(sales_df["product"].unique())
product_sel = st.sidebar.multiselect("Product", product_opts, default=product_opts)

# Apply filters
mask = (
    (sales_df["date"] >= start_d) & (sales_df["date"] <= end_d) &
    (sales_df["region"].isin(regions_sel)) &
    (sales_df["category"].isin(category_sel)) &
    (sales_df["product"].isin(product_sel))
)
f_sales = sales_df.loc[mask].copy()

rev_mask = (
    (reviews_df["date"] >= start_d) & (reviews_df["date"] <= end_d) &
    (reviews_df["region"].isin(regions_sel)) &
    (reviews_df["product"].isin(product_sel))
)
f_reviews = reviews_df.loc[rev_mask].copy()

st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit • Plotly • TextBlob")


# ----------------------------------------------------------------------
# HEADER + KPIs
# ----------------------------------------------------------------------
st.title("📈 Sales Performance & Customer Sentiment Dashboard")
st.caption("Interactive sales analytics combined with NLP-based review sentiment scoring.")

total_revenue = f_sales["revenue"].sum()
total_orders = f_sales["order_id"].nunique()
avg_order_value = total_revenue / total_orders if total_orders else 0
total_units = f_sales["quantity"].sum()

if len(f_reviews):
    avg_polarity = f_reviews["polarity"].mean()
    pct_positive = (f_reviews["sentiment"] == "Positive").mean() * 100
else:
    avg_polarity, pct_positive = 0, 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"${total_revenue:,.0f}")
k2.metric("Total Orders", f"{total_orders:,}")
k3.metric("Avg Order Value", f"${avg_order_value:,.2f}")
k4.metric("Units Sold", f"{total_units:,}")
k5.metric("Avg Sentiment", f"{avg_polarity:+.2f}", f"{pct_positive:.0f}% positive")

st.markdown("---")


# ----------------------------------------------------------------------
# TABS
# ----------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["💰 Sales Overview", "🧭 Product & Region", "💬 Customer Sentiment"])

# ---------------- TAB 1: SALES OVERVIEW ----------------
with tab1:
    col1, col2 = st.columns((2, 1))

    with col1:
        st.subheader("Revenue Trend Over Time")
        trend = f_sales.groupby(pd.Grouper(key="date", freq="W"))["revenue"].sum().reset_index()
        fig = px.line(trend, x="date", y="revenue", markers=True,
                       labels={"date": "Week", "revenue": "Revenue ($)"})
        fig.update_traces(line_color="#6366F1")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Revenue by Channel")
        by_channel = f_sales.groupby("sales_channel")["revenue"].sum().reset_index()
        fig = px.pie(by_channel, names="sales_channel", values="revenue", hole=0.45,
                      color_discrete_sequence=px.colors.sequential.Purples_r)
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Monthly Revenue vs Units Sold")
        monthly = f_sales.groupby(pd.Grouper(key="date", freq="M")).agg(
            revenue=("revenue", "sum"), units=("quantity", "sum")
        ).reset_index()
        fig = go.Figure()
        fig.add_bar(x=monthly["date"], y=monthly["revenue"], name="Revenue", marker_color="#818CF8")
        fig.add_trace(go.Scatter(x=monthly["date"], y=monthly["units"], name="Units Sold",
                                  yaxis="y2", mode="lines+markers", line_color="#F97316"))
        fig.update_layout(
            yaxis=dict(title="Revenue ($)"),
            yaxis2=dict(title="Units Sold", overlaying="y", side="right"),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.subheader("Discount Impact on Revenue")
        disc = f_sales.groupby("discount_pct")["revenue"].sum().reset_index()
        fig = px.bar(disc, x="discount_pct", y="revenue",
                      labels={"discount_pct": "Discount %", "revenue": "Revenue ($)"},
                      color="revenue", color_continuous_scale="Purples")
        st.plotly_chart(fig, use_container_width=True)

# ---------------- TAB 2: PRODUCT & REGION ----------------
with tab2:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top Products by Revenue")
        top_products = f_sales.groupby("product")["revenue"].sum().sort_values(ascending=True).reset_index()
        fig = px.bar(top_products, x="revenue", y="product", orientation="h",
                      labels={"revenue": "Revenue ($)", "product": ""},
                      color="revenue", color_continuous_scale="Blues")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Revenue Share by Region")
        by_region = f_sales.groupby("region")["revenue"].sum().reset_index()
        fig = px.treemap(by_region, path=["region"], values="revenue",
                          color="revenue", color_continuous_scale="Teal")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Category Performance by Region (Heatmap)")
    pivot = f_sales.pivot_table(index="category", columns="region", values="revenue", aggfunc="sum", fill_value=0)
    fig = px.imshow(pivot, text_auto=".0f", color_continuous_scale="Purples",
                     labels=dict(color="Revenue ($)"))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sales Data (filtered)")
    st.dataframe(f_sales.sort_values("date", ascending=False), use_container_width=True, height=300)

# ---------------- TAB 3: CUSTOMER SENTIMENT ----------------
with tab3:
    if f_reviews.empty:
        st.info("No reviews match the current filters.")
    else:
        col1, col2 = st.columns((1, 2))

        with col1:
            st.subheader("Sentiment Distribution")
            sent_counts = f_reviews["sentiment"].value_counts().reset_index()
            sent_counts.columns = ["sentiment", "count"]
            color_map = {"Positive": "#22C55E", "Neutral": "#94A3B8", "Negative": "#EF4444"}
            fig = px.pie(sent_counts, names="sentiment", values="count", hole=0.45,
                          color="sentiment", color_discrete_map=color_map)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Sentiment Trend Over Time")
            sent_trend = f_reviews.groupby([pd.Grouper(key="date", freq="M"), "sentiment"]).size().reset_index(name="count")
            fig = px.area(sent_trend, x="date", y="count", color="sentiment",
                           color_discrete_map=color_map)
            st.plotly_chart(fig, use_container_width=True)

        col3, col4 = st.columns(2)
        with col3:
            st.subheader("Avg Sentiment Polarity by Product")
            by_prod = f_reviews.groupby("product")["polarity"].mean().sort_values().reset_index()
            fig = px.bar(by_prod, x="polarity", y="product", orientation="h",
                          color="polarity", color_continuous_scale="RdYlGn",
                          labels={"polarity": "Avg Polarity (-1 to 1)", "product": ""})
            st.plotly_chart(fig, use_container_width=True)

        with col4:
            st.subheader("Polarity vs Subjectivity")
            fig = px.scatter(f_reviews, x="subjectivity", y="polarity", color="sentiment",
                              color_discrete_map=color_map, hover_data=["product", "review_text"],
                              labels={"subjectivity": "Subjectivity (0=fact, 1=opinion)",
                                      "polarity": "Polarity (-1=neg, 1=pos)"})
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Review Explorer")
        sentiment_filter = st.multiselect("Filter by sentiment", ["Positive", "Neutral", "Negative"],
                                            default=["Positive", "Neutral", "Negative"])
        show_reviews = f_reviews[f_reviews["sentiment"].isin(sentiment_filter)]
        st.dataframe(
            show_reviews[["date", "product", "region", "review_text", "rating", "polarity", "sentiment"]]
            .sort_values("date", ascending=False),
            use_container_width=True, height=350
        )

        st.markdown("#### Try it yourself")
        user_text = st.text_area("Type a review to see its sentiment score:", "The product quality was amazing!")
        if user_text.strip():
            blob = TextBlob(user_text)
            p = blob.sentiment.polarity
            label = "Positive 😀" if p > 0.1 else "Negative 😞" if p < -0.1 else "Neutral 😐"
            st.write(f"**Polarity:** {p:.2f}  |  **Subjectivity:** {blob.sentiment.subjectivity:.2f}  |  **Sentiment:** {label}")
