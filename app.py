import streamlit as st
import pandas as pd
import plotly.express as px
from itertools import combinations
from collections import Counter


# -------------------------------------------------
# Page Configuration
# -------------------------------------------------

st.set_page_config(
    page_title="Online Retail Sales Analysis",
    page_icon="🛒",
    layout="wide"
)


# -------------------------------------------------
# Title
# -------------------------------------------------

st.title("🛒 Online Retail Sales Analysis")
st.write("Analyze online retail sales, products, customers, revenue and returns.")


# -------------------------------------------------
# Load Dataset
# -------------------------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("supermarket_data.csv")

    df.columns = df.columns.str.strip()

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"],
        errors="coerce"
    )

    df["Revenue"] = df["Quantity"] * df["Price"]

    return df


df = load_data()


# -------------------------------------------------
# Sidebar
# -------------------------------------------------

st.sidebar.header("🔎 Filters")

countries = sorted(df["Country"].dropna().unique())

selected_country = st.sidebar.multiselect(
    "Select Country",
    countries,
    default=[]
)


if selected_country:
    filtered_df = df[df["Country"].isin(selected_country)].copy()
else:
    filtered_df = df.copy()


# -------------------------------------------------
# KPI Section
# -------------------------------------------------

total_revenue = filtered_df["Revenue"].sum()

total_orders = filtered_df["Invoice"].nunique()

total_products = filtered_df["Description"].nunique()

total_customers = filtered_df["Customer ID"].nunique()

aov = total_revenue / total_orders if total_orders != 0 else 0


col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "💰 Total Revenue",
    f"£{total_revenue:,.2f}"
)

col2.metric(
    "🧾 Total Orders",
    f"{total_orders:,}"
)

col3.metric(
    "📦 Products",
    f"{total_products:,}"
)

col4.metric(
    "👥 Customers",
    f"{total_customers:,}"
)

col5.metric(
    "💵 Average Order Value",
    f"£{aov:,.2f}"
)


st.divider()


# -------------------------------------------------
# Tabs
# -------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Overview",
        "📦 Products",
        "🌍 Countries",
        "🔄 Customers",
        "↩️ Returns"
    ]
)


# =================================================
# TAB 1 - OVERVIEW
# =================================================

with tab1:

    st.header("📊 Sales Overview")

    sales_df = filtered_df[
        (filtered_df["Quantity"] > 0) &
        (filtered_df["Price"] > 0)
    ].copy()


    # Monthly Sales

    sales_df["Month"] = sales_df["InvoiceDate"].dt.to_period("M").astype(str)

    monthly_sales = (
        sales_df
        .groupby("Month")["Revenue"]
        .sum()
        .reset_index()
    )


    fig = px.line(
        monthly_sales,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # Day Sales

    sales_df["Day"] = sales_df["InvoiceDate"].dt.day_name()

    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    day_sales = (
        sales_df
        .groupby("Day")["Revenue"]
        .sum()
        .reindex(day_order)
        .reset_index()
    )


    fig = px.bar(
        day_sales,
        x="Day",
        y="Revenue",
        title="Sales by Day"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # Hourly Orders

    sales_df["Hour"] = sales_df["InvoiceDate"].dt.hour

    hourly_sales = (
        sales_df
        .groupby("Hour")["Invoice"]
        .nunique()
        .reset_index(name="Orders")
    )


    fig = px.bar(
        hourly_sales,
        x="Hour",
        y="Orders",
        title="Orders by Hour"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =================================================
# TAB 2 - PRODUCTS
# =================================================

with tab2:

    st.header("📦 Product Analysis")


    # Top 10 Products

    top_products = (
        filtered_df
        .groupby("Description")["Quantity"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )


    fig = px.bar(
        top_products,
        x="Quantity",
        y="Description",
        orientation="h",
        title="Top 10 Best-Selling Products"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # Lowest Selling Products

    low_products = (
        filtered_df
        .groupby("Description")["Quantity"]
        .sum()
        .sort_values()
        .head(10)
        .reset_index()
    )


    fig = px.bar(
        low_products,
        x="Quantity",
        y="Description",
        orientation="h",
        title="Top 10 Lowest-Selling Products"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # Product Pairs

    st.subheader("🛍️ Frequently Purchased Product Pairs")

    basket = (
        filtered_df
        .groupby("Invoice")["Description"]
        .apply(list)
    )


    pair_counter = Counter()


    for products in basket:

        products = list(set(products))

        pair_counter.update(
            combinations(products, 2)
        )


    top_pairs = pd.DataFrame(
        pair_counter.most_common(10),
        columns=["Product Pair", "Frequency"]
    )


    st.dataframe(
        top_pairs,
        use_container_width=True
    )


# =================================================
# TAB 3 - COUNTRIES
# =================================================

with tab3:

    st.header("🌍 Country Analysis")


    country_sales = (
        filtered_df
        .groupby("Country")
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("Invoice", "nunique")
        )
        .reset_index()
    )


    country_sales["AOV"] = (
        country_sales["Revenue"] /
        country_sales["Orders"]
    )


    top_countries = (
        country_sales
        .sort_values("Revenue", ascending=False)
        .head(10)
    )


    fig = px.bar(
        top_countries,
        x="Country",
        y="Revenue",
        title="Top 10 Countries by Revenue"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # Country AOV

    top_aov = (
        country_sales
        .sort_values("AOV", ascending=False)
        .head(10)
    )


    fig = px.bar(
        top_aov,
        x="Country",
        y="AOV",
        title="Top 10 Countries by Average Order Value"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =================================================
# TAB 4 - CUSTOMERS
# =================================================

with tab4:

    st.header("👥 Customer Analysis")


    # Repeat Customers

    customer_orders = (
        filtered_df
        .groupby("Customer ID")["Invoice"]
        .nunique()
    )


    repeat_customers = customer_orders[
        customer_orders > 1
    ]


    col1, col2 = st.columns(2)


    col1.metric(
        "Repeat Customers",
        f"{repeat_customers.count():,}"
    )


    col2.metric(
        "Total Customers",
        f"{customer_orders.count():,}"
    )


    # Top Customers

    top_customers = (
        customer_orders
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )


    top_customers.columns = [
        "Customer ID",
        "Number of Orders"
    ]


    st.subheader("🏆 Top 10 Customers")

    st.dataframe(
        top_customers,
        use_container_width=True
    )


    # Purchase Gap

    orders = (
        filtered_df
        .groupby(
            ["Customer ID", "Invoice"]
        )["InvoiceDate"]
        .min()
        .reset_index()
    )


    orders = orders.sort_values(
        ["Customer ID", "InvoiceDate"]
    )


    orders["Days_Between"] = (
        orders
        .groupby("Customer ID")["InvoiceDate"]
        .diff()
        .dt.days
    )


    avg_days = orders["Days_Between"].mean()


    st.metric(
        "Average Time Between Purchases",
        f"{avg_days:.2f} days"
    )


    # Churn Risk

    latest_date = filtered_df["InvoiceDate"].max()

    customer_last_purchase = (
        filtered_df
        .groupby("Customer ID")["InvoiceDate"]
        .max()
    )


    recency = (
        latest_date -
        customer_last_purchase
    ).dt.days


    churn_risk = (
        recency
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )


    churn_risk.columns = [
        "Customer ID",
        "Days Since Last Purchase"
    ]


    st.subheader("⚠️ Customers with Highest Recency")

    st.dataframe(
        churn_risk,
        use_container_width=True
    )


# =================================================
# TAB 5 - RETURNS
# =================================================

with tab5:

    st.header("↩️ Return Analysis")


    total_transactions = len(filtered_df)


    return_transactions = len(
        filtered_df[
            filtered_df["Quantity"] < 0
        ]
    )


    return_percentage = (
        return_transactions /
        total_transactions * 100
        if total_transactions != 0
        else 0
    )


    return_revenue = filtered_df[
        filtered_df["Quantity"] < 0
    ]["Revenue"].sum()


    col1, col2, col3 = st.columns(3)


    col1.metric(
        "Return Transactions",
        f"{return_transactions:,}"
    )


    col2.metric(
        "Return Percentage",
        f"{return_percentage:.2f}%"
    )


    col3.metric(
        "Revenue Lost",
        f"£{abs(return_revenue):,.2f}"
    )


    # Most Returned Products

    returned_products = (
        filtered_df[
            filtered_df["Quantity"] < 0
        ]
        .groupby("Description")["Quantity"]
        .sum()
        .sort_values()
        .head(10)
        .reset_index()
    )


    fig = px.bar(
        returned_products,
        x="Quantity",
        y="Description",
        orientation="h",
        title="Top 10 Most Returned Products"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # Return Rate by Country

    total_txn = (
        filtered_df
        .groupby("Country")["Invoice"]
        .count()
    )


    return_txn = (
        filtered_df[
            filtered_df["Quantity"] < 0
        ]
        .groupby("Country")["Invoice"]
        .count()
    )


    return_rate = (
        return_txn /
        total_txn * 100
    ).fillna(0)


    top_return_rate = (
        return_rate
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )


    top_return_rate.columns = [
        "Country",
        "Return Rate"
    ]


    fig = px.bar(
        top_return_rate,
        x="Country",
        y="Return Rate",
        title="Top 10 Countries by Return Rate"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


# -------------------------------------------------
# Footer
# -------------------------------------------------

st.divider()

st.caption(
    "Built with Python, Pandas, Plotly and Streamlit"
)