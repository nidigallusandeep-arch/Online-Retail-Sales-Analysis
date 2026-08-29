import streamlit as st
import pandas as pd
import numpy as np


# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Product Pricing & Discount Analysis",
    page_icon="🛍️",
    layout="wide"
)


# --------------------------------------------------
# Load Dataset
# --------------------------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("supermarket_data 2.csv")

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # Convert price columns to numbers
    df["Price"] = pd.to_numeric(
        df["Price"],
        errors="coerce"
    )

    df["DiscountedPrice"] = pd.to_numeric(
        df["DiscountedPrice"],
        errors="coerce"
    )

    # Discount amount
    df["Discount_Amount"] = (
        df["Price"] - df["DiscountedPrice"]
    )

    # Discount percentage
    df["Discount_Percentage"] = (
        (df["Price"] - df["DiscountedPrice"])
        / df["Price"]
    ) * 100

    # Remove invalid values
    df["Discount_Percentage"] = (
        df["Discount_Percentage"]
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0)
    )

    df["Discount_Amount"] = (
        df["Discount_Amount"]
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0)
    )

    return df


df = load_data()


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.header("📁 Data")

st.sidebar.success(
    f"Dataset Loaded\n\n"
    f"Products: {len(df):,}"
)

st.sidebar.header("🔎 Filters")


# Category Filter
categories = sorted(
    df["Category"]
    .dropna()
    .astype(str)
    .unique()
)

selected_categories = st.sidebar.multiselect(
    "Category",
    categories
)


# Brand Filter
brands = sorted(
    df["Brand"]
    .dropna()
    .astype(str)
    .unique()
)

selected_brands = st.sidebar.multiselect(
    "Brand",
    brands
)


# --------------------------------------------------
# Apply Filters
# --------------------------------------------------

filtered_df = df.copy()


if selected_categories:
    filtered_df = filtered_df[
        filtered_df["Category"]
        .astype(str)
        .isin(selected_categories)
    ]


if selected_brands:
    filtered_df = filtered_df[
        filtered_df["Brand"]
        .astype(str)
        .isin(selected_brands)
    ]


# --------------------------------------------------
# Title
# --------------------------------------------------

st.title(
    "🛍️ Product Pricing and Discount Analysis"
)

st.write(
    "D-Mart product pricing, categories, "
    "brands and discount analysis"
)


# --------------------------------------------------
# KPI
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)


with col1:
    st.metric(
        "Products",
        f"{len(filtered_df):,}"
    )


with col2:
    avg_price = filtered_df["Price"].mean()

    st.metric(
        "Avg Price",
        f"₹{avg_price:,.2f}"
    )


with col3:
    avg_discount = (
        filtered_df["Discount_Percentage"]
        .mean()
    )

    st.metric(
        "Avg Discount",
        f"{avg_discount:.2f}%"
    )


with col4:
    avg_discount_amount = (
        filtered_df["Discount_Amount"]
        .mean()
    )

    st.metric(
        "Avg Discount Amount",
        f"₹{avg_discount_amount:,.2f}"
    )


st.divider()


# --------------------------------------------------
# Tabs
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Overview",
        "📦 Categories",
        "🏢 Brands",
        "💰 Discounts",
        "🔎 Product Search"
    ]
)


# ==================================================
# TAB 1 - OVERVIEW
# ==================================================

with tab1:

    st.header("Dataset Overview")

    col1, col2 = st.columns(2)


    # Top Categories

    with col1:

        st.subheader(
            "Top 10 Categories by Product Count"
        )

        category_count = (
            filtered_df["Category"]
            .value_counts()
            .head(10)
        )

        st.bar_chart(category_count)


    # Price Distribution

    with col2:

        st.subheader(
            "Product Price Distribution"
        )

        price_data = filtered_df["Price"].dropna()

        price_bins = pd.cut(
            price_data,
            bins=10
        )

        price_distribution = (
            price_bins
            .value_counts()
            .sort_index()
        )

        price_distribution.index = (
            price_distribution.index.astype(str)
        )

        st.bar_chart(price_distribution)


    # Dataset preview

    st.subheader("Dataset Preview")

    st.dataframe(
        filtered_df.head(20),
        use_container_width=True
    )


# ==================================================
# TAB 2 - CATEGORIES
# ==================================================

with tab2:

    st.header("📦 Category Analysis")


    category_summary = (
        filtered_df
        .groupby("Category")
        .agg(
            Products=("Name", "count"),
            Avg_Price=("Price", "mean"),
            Avg_Discount=(
                "Discount_Percentage",
                "mean"
            ),
            Avg_Discount_Amount=(
                "Discount_Amount",
                "mean"
            )
        )
        .sort_values(
            "Products",
            ascending=False
        )
        .round(2)
    )


    st.subheader("Category Summary")

    st.dataframe(
        category_summary,
        use_container_width=True
    )


    st.subheader(
        "Top Categories by Product Count"
    )

    st.bar_chart(
        category_summary["Products"].head(15)
    )


# ==================================================
# TAB 3 - BRANDS
# ==================================================

with tab3:

    st.header("🏢 Brand Analysis")


    brand_summary = (
        filtered_df
        .groupby("Brand")
        .agg(
            Products=("Name", "count"),
            Avg_Price=("Price", "mean"),
            Avg_Discount=(
                "Discount_Percentage",
                "mean"
            ),
            Avg_Discount_Amount=(
                "Discount_Amount",
                "mean"
            )
        )
        .sort_values(
            "Products",
            ascending=False
        )
        .round(2)
    )


    st.subheader("Top Brands")

    st.bar_chart(
        brand_summary["Products"].head(15)
    )


    st.subheader("Brand Summary")

    st.dataframe(
        brand_summary,
        use_container_width=True
    )


# ==================================================
# TAB 4 - DISCOUNTS
# ==================================================

with tab4:

    st.header("💰 Discount Analysis")


    # Average discount by category

    st.subheader(
        "Categories with Highest Average Discounts"
    )


    category_discount = (
        filtered_df
        .groupby("Category")
        ["Discount_Percentage"]
        .mean()
        .sort_values(
            ascending=False
        )
        .head(15)
        .round(2)
    )


    st.bar_chart(category_discount)


    # Top discounted products

    st.subheader(
        "Top 10 Discounted Products"
    )


    top_discounted = (
        filtered_df
        .sort_values(
            "Discount_Percentage",
            ascending=False
        )
        .head(10)
    )


    st.dataframe(
        top_discounted[
            [
                "Name",
                "Brand",
                "Category",
                "Price",
                "DiscountedPrice",
                "Discount_Amount",
                "Discount_Percentage"
            ]
        ],
        use_container_width=True
    )


# ==================================================
# TAB 5 - PRODUCT SEARCH
# ==================================================

with tab5:

    st.header("🔎 Product Search")


    search_text = st.text_input(
        "Enter product name"
    )


    if search_text:

        search_result = filtered_df[
            filtered_df["Name"]
            .astype(str)
            .str.contains(
                search_text,
                case=False,
                na=False
            )
        ]


        st.write(
            f"Found {len(search_result):,} products"
        )


        st.dataframe(
            search_result[
                [
                    "Name",
                    "Brand",
                    "Category",
                    "Price",
                    "DiscountedPrice",
                    "Discount_Amount",
                    "Discount_Percentage"
                ]
            ],
            use_container_width=True
        )

    else:

        st.info(
            "Enter a product name to search."
        )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "Built with Python, Pandas and Streamlit"
)