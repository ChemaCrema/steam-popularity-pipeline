import streamlit as st
import pandas as pd

df = pd.read_csv("data/silver/steam_clean.csv")
gold = pd.read_csv("data/gold/steam_analytics.csv")
top_value = pd.read_csv("data/gold/top_value_games.csv")

st.title("Steam Game Popularity Analytics")

st.subheader("Pipeline summary")
st.dataframe(gold)

st.subheader("Top 10 valuable games")
st.write("Games ranked by popularity, review quality, and discount.")
st.dataframe(
    top_value[[
        "name", "price", "discount", "positive",
        "negative", "review_score", "popularity_score", "value_score"
    ]]
)

st.subheader("Steam games dataset")
st.dataframe(df)

st.subheader("Top discounted games")
st.dataframe(
    df.sort_values("discount", ascending=False)
      .head(10)[["name", "price", "discount", "positive", "review_score", "value_score"]]
)

st.subheader("Price distribution")
st.bar_chart(df["price"])

st.subheader("Discount distribution")
st.bar_chart(df["discount"])

st.subheader("Popularity label distribution")
st.bar_chart(df["is_popular"].value_counts())

st.subheader("Top games by value score")
st.bar_chart(top_value.set_index("name")["value_score"])
