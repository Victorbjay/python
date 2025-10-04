import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

st.set_page_config(page_title="CORD-19 Metadata Explorer", layout="wide")

st.title("🦠 CORD-19 Metadata Explorer")
st.write("Interactive exploration of the CORD-19 metadata (sample or full dataset).")

# ----------------------------
# Load the dataset
# ----------------------------
DATA_PATH = "data/metadata.csv"

if not os.path.exists(DATA_PATH):
    st.error(f"⚠️ metadata.csv not found at {DATA_PATH}. Please place it in the data/ folder.")
    st.stop()

df = pd.read_csv(DATA_PATH)

# Clean publish_time -> datetime
df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")
df["year"] = df["publish_time"].dt.year

st.success(f"✅ Loaded dataset with {df.shape[0]} rows and {df.shape[1]} columns")

# ----------------------------
# Filters
# ----------------------------
with st.sidebar:
    st.header("🔍 Filters")

    # Year range filter
    years = df["year"].dropna().unique()
    if len(years) > 0:
        min_year, max_year = int(df["year"].min()), int(df["year"].max())
        year_range = st.slider("Select Year Range", min_year, max_year, (min_year, max_year))
        df = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]

    # Journal filter
    journals = df["journal"].dropna().unique().tolist()
    selected_journal = st.selectbox("Filter by Journal", ["All"] + journals)
    if selected_journal != "All":
        df = df[df["journal"] == selected_journal]

    # Keyword search in titles
    keyword = st.text_input("Search in Titles")
    if keyword:
        df = df[df["title"].str.contains(keyword, case=False, na=False)]

# ----------------------------
# Dataset Preview
# ----------------------------
st.subheader("📊 Dataset Overview")
st.dataframe(df.head(20))

# ----------------------------
# Visualizations
# ----------------------------
st.subheader("📈 Visualizations")

col1, col2 = st.columns(2)

# Publications over time
with col1:
    year_counts = df["year"].value_counts().sort_index()
    fig, ax = plt.subplots()
    sns.lineplot(x=year_counts.index, y=year_counts.values, marker="o", ax=ax)
    ax.set_title("Publications Over Time")
    ax.set_xlabel("Year")
    ax.set_ylabel("Count")
    st.pyplot(fig)

# Top Journals
with col2:
    top_journals = df["journal"].value_counts().head(10)
    fig, ax = plt.subplots()
    sns.barplot(x=top_journals.values, y=top_journals.index, ax=ax, palette="viridis")
    ax.set_title("Top 10 Journals")
    ax.set_xlabel("Number of Papers")
    st.pyplot(fig)
