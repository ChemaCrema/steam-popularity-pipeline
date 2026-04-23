import streamlit as st
import pandas as pd

df = pd.read_csv("data/silver/clean_data.csv")

st.title("Game & Anime Analytics")

st.subheader("Dataset")
st.dataframe(df)

st.subheader("Average score by type")
st.bar_chart(df.groupby("type")["score"].mean())