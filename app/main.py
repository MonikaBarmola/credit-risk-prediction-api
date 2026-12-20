import io
import joblib
import pandas as pd
from fastapi import FastAPI, UploadFile, HTTPException

app = FastAPI(title="Credit Risk Prediction API")

model = joblib.load("model/xgb_model.pkl")
columns = joblib.load("model/columns.pkl")
raw_columns = joblib.load("model/raw_columns.pkl")
EDU = joblib.load("model/education_map.pkl")
CAT = ['MARITALSTATUS', 'GENDER', 'last_prod_enq2', 'first_prod_enq2']


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in raw_columns if c not in df.columns]
    if missing:
        raise HTTPException(400, f"Missing columns: {missing}")
    X = df[raw_columns].copy()
    X["EDUCATION"] = X["EDUCATION"].map(EDU)
    if X["EDUCATION"].isna().any():
        raise HTTPException(400, "Unknown EDUCATION value")
    X = pd.get_dummies(X, columns=CAT, dtype=int)
    return X.reindex(columns=columns, fill_value=0)


@app.get("/health")
def health_check():
    return {"status": "OK", "model_loaded": model is not None}


@app.post("/predict")
async def predict(file: UploadFile):
    df = pd.read_excel(io.BytesIO(await file.read()))
    preds = model.predict(preprocess(df))
    df["Risk_Category"] = ["P" + str(int(p) + 1) for p in preds]
    keep = ["PROSPECTID", "Risk_Category"] if "PROSPECTID" in df.columns else ["Risk_Category"]
    return df[keep].to_dict("records")