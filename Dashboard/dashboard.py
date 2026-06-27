import streamlit as st
import pandas as pd
import plotly.express as px
import os

# -----------------------------
# PAGE CONFIG (MUST BE FIRST)
# -----------------------------
st.set_page_config(
    page_title="Predictive Sales Forecast Dashboard",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Predictive Sales Forecast Dashboard")

# -----------------------------
# LOAD DATA
# -----------------------------
csv_path = "../Dataset/Sample - Superstore.csv"

if not os.path.exists(csv_path):
    st.error(f"Dataset not found!\n\nExpected location:\n{csv_path}")
    st.write("Current Working Directory:")
    st.code(os.getcwd())
    st.stop()

try:
    df = pd.read_csv(csv_path, encoding="latin1")
except Exception as e:
    st.error("Unable to read the dataset.")
    st.exception(e)
    st.stop()

# -----------------------------
# SHOW DATASET INFO
# -----------------------------
st.success("Dataset Loaded Successfully!")

st.write("Dataset Shape:", df.shape)

st.write("Columns:")
st.write(df.columns.tolist())

# -----------------------------
# DATE CONVERSION
# -----------------------------
df["Order Date"] = pd.to_datetime(df["Order Date"])

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("Filters")

region = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

category = st.sidebar.multiselect(
    "Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

segment = st.sidebar.multiselect(
    "Segment",
    options=sorted(df["Segment"].unique()),
    default=sorted(df["Segment"].unique())
)

filtered_df = df[
    (df["Region"].isin(region)) &
    (df["Category"].isin(category)) &
    (df["Segment"].isin(segment))
]

# -----------------------------
# KPI CARDS
# -----------------------------
st.subheader("Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Sales", f"${filtered_df['Sales'].sum():,.2f}")
c2.metric("Total Profit", f"${filtered_df['Profit'].sum():,.2f}")
c3.metric("Orders", filtered_df["Order ID"].nunique())
c4.metric("Quantity", int(filtered_df["Quantity"].sum()))

st.divider()

# -----------------------------
# MONTHLY SALES
# -----------------------------
monthly = filtered_df.copy()

monthly["Month"] = monthly["Order Date"].dt.to_period("M").astype(str)

monthly_sales = monthly.groupby("Month")["Sales"].sum().reset_index()

fig1 = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    markers=True,
    title="Monthly Sales Trend"
)

st.plotly_chart(fig1, use_container_width=True)

# -----------------------------
# CATEGORY SALES
# -----------------------------
col1, col2 = st.columns(2)

category_sales = (
    filtered_df.groupby("Category")["Sales"]
    .sum()
    .reset_index()
)

fig2 = px.bar(
    category_sales,
    x="Category",
    y="Sales",
    color="Category",
    title="Sales by Category"
)

col1.plotly_chart(fig2, use_container_width=True)

# -----------------------------
# REGION SALES
# -----------------------------
region_sales = (
    filtered_df.groupby("Region")["Sales"]
    .sum()
    .reset_index()
)

fig3 = px.pie(
    region_sales,
    names="Region",
    values="Sales",
    hole=0.45,
    title="Sales by Region"
)

col2.plotly_chart(fig3, use_container_width=True)

# -----------------------------
# PROFIT DISTRIBUTION
# -----------------------------
col3, col4 = st.columns(2)

fig4 = px.histogram(
    filtered_df,
    x="Profit",
    nbins=40,
    title="Profit Distribution"
)

col3.plotly_chart(fig4, use_container_width=True)

# -----------------------------
# TOP PRODUCTS
# -----------------------------
top_products = (
    filtered_df.groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig5 = px.bar(
    top_products,
    x="Sales",
    y="Product Name",
    orientation="h",
    title="Top 10 Products"
)

col4.plotly_chart(fig5, use_container_width=True)

# -----------------------------
# DISCOUNT VS SALES
# -----------------------------
fig6 = px.scatter(
    filtered_df,
    x="Discount",
    y="Sales",
    color="Category",
    size="Quantity",
    hover_name="Product Name",
    title="Discount vs Sales"
)

st.plotly_chart(fig6, use_container_width=True)

# -----------------------------
# DATA TABLE
# -----------------------------
st.subheader("Filtered Dataset")

st.dataframe(filtered_df)

# -----------------------------
# DOWNLOAD BUTTON
# -----------------------------
csv = filtered_df.to_csv(index=False)

st.download_button(
    "Download Filtered Data",
    csv,
    file_name="filtered_sales.csv",
    mime="text/csv"
)