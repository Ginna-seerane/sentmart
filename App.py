import streamlit as st
import pandas as pd
from textblob import TextBlob
import plotly.express as px
from datetime import datetime
import os

# -- Custom CSS for modern e-commerce style --
st.markdown("""
<style>
/* General reset and fonts */
body, .main {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background-color: #f5f7fa;
    color: #333333;
}

/* Container card style */
.product-card, .review-card {
    background-color: #ffffff;
    padding: 20px;
    margin-bottom: 24px;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

/* Sidebar styling */
.sidebar .sidebar-content {
    background-color: #e3f2fd;
    padding: 20px;
    border-radius: 12px;
}

/* Product image */
.product-image {
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

/* Buttons */
.stButton > button {
    background-color: #0071e3;
    color: white;
    font-weight: 600;
    border-radius: 8px;
    padding: 10px 24px;
    transition: background-color 0.3s ease;
}
.stButton > button:hover {
    background-color: #005bb5;
}

/* Review sentiment colors */
.sentiment-positive {
    color: #2e7d32;
    font-weight: 600;
}
.sentiment-neutral {
    color: #9e9e9e;
    font-weight: 600;
}
.sentiment-negative {
    color: #d32f2f;
    font-weight: 600;
}

/* Sticky header simulation */
header {
    position: sticky;
    top: 0;
    background: white;
    padding: 10px 0;
    z-index: 10;
    border-bottom: 1px solid #ddd;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

# Setup page config
st.set_page_config(page_title="Sentimart", layout="wide")

# Ensure folders/files exist
if not os.path.exists("data"):
    os.makedirs("data")
if not os.path.exists("assets/product_images"):
    os.makedirs("assets/product_images")

PRODUCTS_FILE = "data/products.csv"
REVIEWS_FILE = "data/reviews.csv"

if not os.path.exists(REVIEWS_FILE):
    pd.DataFrame(columns=["product_id", "review", "sentiment", "date"]).to_csv(REVIEWS_FILE, index=False)

# Load products and reviews
products = pd.read_csv(PRODUCTS_FILE)
reviews_df = pd.read_csv(REVIEWS_FILE)

# Header (sticky simulation)
st.markdown('<header><h1>🛍 Sentimart - Modern E-commerce Demo</h1></header>', unsafe_allow_html=True)

# Sidebar: Category filter + product selector
categories = ["All"] + sorted(products["category"].unique().tolist())
selected_category = st.sidebar.selectbox("Filter by Category", categories)

if selected_category != "All":
    filtered_products = products[products["category"] == selected_category]
else:
    filtered_products = products

product_choice = st.sidebar.selectbox("Select a Product", filtered_products["name"])
selected_product = filtered_products[filtered_products["name"] == product_choice].iloc[0]

# Product display card
st.markdown('<div class="product-card">', unsafe_allow_html=True)
col1, col2 = st.columns([1, 2])

with col1:
    img_path = selected_product.get("image", "")
    if isinstance(img_path, str) and img_path and os.path.exists(img_path):
        st.image(img_path, width=320, use_column_width=False, output_format="auto", caption=selected_product["name"], clamp=True)
    else:
        st.image("https://via.placeholder.com/320x320.png?text=No+Image", width=320)

with col2:
    st.header(selected_product["name"])
    st.markdown(f"### Price: <span style='color:#0071e3;'>${selected_product['price']}</span>", unsafe_allow_html=True)
    st.markdown(f"**Category:** {selected_product['category']}")
    st.markdown("""
    <p>
    This is a sample product description showcasing how you can provide detailed information about your product to help customers make informed decisions.
    </p>
    """, unsafe_allow_html=True)

    if st.button("🛒 Add to Cart"):
        st.success("Added to cart! (Demo only)")

st.markdown('</div>', unsafe_allow_html=True)

# Review submission card
st.markdown('<div class="product-card">', unsafe_allow_html=True)
st.subheader("💬 Leave a Review")
review_text = st.text_area("Write your review here:", height=120)
if st.button("Submit Review"):
    if review_text.strip():
        polarity = TextBlob(review_text).sentiment.polarity
        if polarity > 0:
            sentiment_label = "Positive"
        elif polarity < 0:
            sentiment_label = "Negative"
        else:
            sentiment_label = "Neutral"
        new_review = {
            "product_id": int(selected_product["id"]),
            "review": review_text,
            "sentiment": sentiment_label,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        reviews_df = pd.concat([reviews_df, pd.DataFrame([new_review])], ignore_index=True)
        reviews_df.to_csv(REVIEWS_FILE, index=False)
        st.success(f"Thank you! Your review has been saved with **{sentiment_label}** sentiment.")
    else:
        st.error("Please write a review before submitting.")
st.markdown('</div>', unsafe_allow_html=True)

# Display reviews
st.subheader("📝 Customer Reviews")
product_reviews = reviews_df[reviews_df["product_id"] == int(selected_product["id"])]

if product_reviews.empty:
    st.info("No reviews yet. Be the first to review this product!")
else:
    for _, row in product_reviews.sort_values("date", ascending=False).iterrows():
        color_class = {
            "Positive": "sentiment-positive",
            "Neutral": "sentiment-neutral",
            "Negative": "sentiment-negative"
        }.get(row["sentiment"], "sentiment-neutral")

        st.markdown(f"""
        <div class="review-card">
            <p>{row['review']}</p>
            <p class="{color_class}">Sentiment: {row['sentiment']}</p>
            <small><i>{row['date']}</i></small>
        </div>
        """, unsafe_allow_html=True)

# Sentiment insights charts
st.subheader("📊 Sentiment Insights")

if not product_reviews.empty:
    col1, col2 = st.columns(2)

    with col1:
        pie_fig = px.pie(product_reviews, names="sentiment", title="Sentiment Distribution")
        st.plotly_chart(pie_fig, use_container_width=True)

    with col2:
        sentiment_map = {"Positive": 1, "Neutral": 0, "Negative": -1}
        product_reviews = product_reviews.copy()
        product_reviews["sentiment_score"] = product_reviews["sentiment"].map(sentiment_map)
        product_reviews["date"] = pd.to_datetime(product_reviews["date"])

        line_fig = px.line(
            product_reviews.sort_values("date"),
            x="date",
            y="sentiment_score",
            title="Sentiment Trend Over Time",
            markers=True,
            labels={"sentiment_score": "Sentiment Score (-1 to 1)", "date": "Date"}
        )
        st.plotly_chart(line_fig, use_container_width=True)
else:
    st.info("No sentiment data available yet.")

