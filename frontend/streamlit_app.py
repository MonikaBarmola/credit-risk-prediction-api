import os
import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000/predict")

st.set_page_config(page_title="Credit Risk Prediction", layout="wide")
st.title("Credit Risk Prediction")
st.write("Upload an Excel file of applicants to get a risk category (P1 to P4) for each one.")

file = st.file_uploader("Applicant file (.xlsx)", type=["xlsx"])

if file is not None:
    st.subheader("Preview")
    st.dataframe(pd.read_excel(file).head(10))

    if st.button("Predict risk"):
        try:
            resp = requests.post(
                API_URL,
                files={"file": (file.name, file.getvalue())},
                timeout=60,
            )
        except requests.exceptions.ConnectionError:
            st.error("Cannot reach the API. Is it running on port 8000?")
            st.stop()

        if resp.status_code != 200:
            st.error(resp.json().get("detail", resp.text))
        else:
            result = pd.DataFrame(resp.json())
            st.success(f"Predicted {len(result)} applicants")

            counts = result["Risk_Category"].value_counts().sort_index()
            col1, col2 = st.columns(2)
            col1.subheader("Applicants per risk category")
            col1.bar_chart(counts)
            col2.subheader("Predictions")
            col2.dataframe(result, height=350)

            st.download_button(
                "Download predictions (CSV)",
                result.to_csv(index=False),
                "predictions.csv",
                "text/csv",
            )