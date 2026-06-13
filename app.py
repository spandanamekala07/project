import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Global News Explorer",
    page_icon="📰",
    layout="wide"
)

# -----------------------------
# API Configuration
# -----------------------------
API_KEY = st.secrets["NEWS_API_KEY"]
BASE_URL = "https://newsapi.org/v2/top-headlines"

# -----------------------------
# Cache News Requests
# -----------------------------
@st.cache_data(ttl=300)
def fetch_news(country, category, keyword, page_size):
    params = {
        "apiKey": API_KEY,
        "pageSize": page_size
    }

    if country:
        params["country"] = country

    if category:
        params["category"] = category

    if keyword:
        params["q"] = keyword

    response = requests.get(BASE_URL, params=params)

    if response.status_code == 200:
        return response.json()
    return None


# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.title("⚙️ News Filters")

countries = {
    "India": "in",
    "United States": "us",
    "United Kingdom": "gb",
    "Australia": "au",
    "Canada": "ca",
    "Germany": "de",
    "France": "fr",
    "Japan": "jp"
}

categories = [
    "",
    "business",
    "entertainment",
    "general",
    "health",
    "science",
    "sports",
    "technology"
]

selected_country = st.sidebar.selectbox(
    "Select Country",
    list(countries.keys())
)

selected_category = st.sidebar.selectbox(
    "Select Category",
    categories
)

keyword = st.sidebar.text_input(
    "Search Keyword",
    placeholder="AI, Tesla, Cricket..."
)

article_count = st.sidebar.slider(
    "Number of Articles",
    min_value=5,
    max_value=100,
    value=20
)

# -----------------------------
# Main Page
# -----------------------------
st.title("📰 Global News Explorer")
st.caption("Search and explore the latest headlines worldwide.")

if st.button("Fetch News", type="primary"):

    with st.spinner("Fetching latest news..."):

        data = fetch_news(
            countries[selected_country],
            selected_category,
            keyword,
            article_count
        )

    if data and data["status"] == "ok":

        articles = data["articles"]

        if not articles:
            st.warning("No articles found.")
        else:

            df = pd.DataFrame([
                {
                    "Title": a["title"],
                    "Source": a["source"]["name"],
                    "Published": a["publishedAt"],
                    "URL": a["url"]
                }
                for a in articles
            ])

            sort_option = st.selectbox(
                "Sort Articles",
                ["Newest First", "Oldest First"]
            )

            df["Published"] = pd.to_datetime(df["Published"])

            if sort_option == "Newest First":
                df = df.sort_values(
                    by="Published",
                    ascending=False
                )
            else:
                df = df.sort_values(
                    by="Published",
                    ascending=True
                )

            st.success(f"Found {len(df)} articles")

            for _, row in df.iterrows():

                st.markdown("---")

                st.subheader(row["Title"])

                col1, col2 = st.columns([1, 3])

                with col1:
                    st.write("**Source:**")
                    st.write(row["Source"])

                with col2:
                    st.write("**Published:**")
                    st.write(
                        row["Published"].strftime(
                            "%d %b %Y %I:%M %p"
                        )
                    )

                st.link_button(
                    "Read Full Article",
                    row["URL"]
                )

    else:
        st.error("Unable to fetch news. Check API key or try again later.")