import streamlit as st
import pandas as pd

df = pd.read_csv("data/silver/steam_clean.csv")
gold = pd.read_csv("data/gold/steam_analytics.csv")

st.title("Steam Game Popularity Analytics")

st.subheader("Pipeline summary")
st.dataframe(gold)

st.subheader("Steam games dataset")
st.dataframe(df)

st.subheader("Top discounted games")
st.dataframe(df.sort_values("discount", ascending=False).head(10))

st.subheader("Price distribution")
st.bar_chart(df["price"])

st.subheader("Discount distribution")
st.bar_chart(df["discount"])

st.subheader("Popularity label distribution")
st.bar_chart(df["is_popular"].value_counts())
