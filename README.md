# credit-risk-prediction-api

## Brief One-Line Summary
A machine learning model that predicts a loan applicant's credit risk category (P1-P4) using bureau and demographic data, served through a FastAPI service packaged with Docker, helping lenders make informed loan approval decisions before disbursing credit.

## Overview
This project builds an end-to-end credit risk classification system for a lending institution. Instead of a simple approve/reject decision, the model sorts each applicant into one of four risk tiers, from safest (P1) to riskiest (P4), based on their credit bureau history, existing loan accounts, delinquency behavior, and demographic details. The final model is trained, tuned, evaluated, and served through a REST API that runs in a Docker container. A Streamlit web page lets non-technical users upload an Excel file of applicants and see the predicted risk category for each one.

## Demo

### FastAPI interactive docs:
 `POST /predict` takes an Excel file and returns each applicant's risk category as JSON:

![API demo](docs/images/api_demo.png)


### Streamlit web interface. Upload applicant data:

![Streamlit upload](docs/images/streamlit_upload.png)


### Get P1–P4 risk predictions:

![Streamlit result](docs/images/streamlit_result.png)



## Problem Statement
When a bank receives a loan application, it must decide whether to approve the loan and, if so, on what terms, all while minimizing the risk of default. Manual underwriting is slow, inconsistent, and doesn't scale. This project addresses that by building a predictive model that estimates an applicant's risk category **upfront**, before any loan is disbursed, so lending decisions can be made faster and more consistently.

## Dataset
Two datasets, joined on a unique applicant ID (`PROSPECTID`), about 51,000 applicants:

- **case_study1.xlsx** - Trade-line (loan account) summary: total loans, active/closed accounts, missed payments, and loan type breakdown (auto, credit card, home, personal, gold, etc.)
- **case_study2.xlsx** - Bureau and demographic data: delinquency history, days-past-due (DPD) buckets, credit enquiries, credit utilization, marital status, education, age, gender, income, employment tenure, and the target variable `Approved_Flag` (P1-P4)
- **Test_Sample.xlsx** - 100 applicants taken from the training data, used only to check that the API works

**Data leakage:** the bureau `Credit_Score` column in case_study2 almost determines the target category, so it was **excluded**. With it, accuracy was about 99% and misleading. Without it, accuracy is about 78%, which reflects the real behavioural signal.
## Tools and Technologies
- **Language:** Python
- **Libraries:** pandas, NumPy, scikit-learn, XGBoost, statsmodels, SciPy, joblib
- **Techniques:** Statistical feature selection (VIF, ANOVA, Chi-square), classification modeling, hyperparameter tuning (GridSearchCV)
- **Serving and deployment:** FastAPI, Uvicorn, Docker (image published on Docker Hub), Streamlit
- **IDE:** VS Code

## Project Structure

~~~
credit-risk-prediction-api/
│
├── app/
│   └── main.py                    # FastAPI service (/predict, /health)
│
├── frontend/
│   └── streamlit_app.py           # Streamlit web interface
│
├── model/                         # Saved model and metadata (.pkl)
│   ├── xgb_model.pkl
│   ├── columns.pkl
│   ├── raw_columns.pkl
│   └── education_map.pkl
│
├── data/
│   ├── case_study1.xlsx
│   ├── case_study2.xlsx
│   └── Test_Sample.xlsx
│
├── src/
│   └── credit_risk_prediction.py  # Training script (saves model to model/)
│
├── Dockerfile                     # Container build instructions
├── .dockerignore
├── .gitignore
├── requirements.txt               # Dependencies for the API
└── README.md
~~~


## Methods
1. **Data Cleaning & Merging** - Removed invalid placeholder values (`-99999`) and merged the two datasets on `PROSPECTID`. Columns with more than 10,000 missing values were dropped; for the rest, rows with missing values were dropped.
2. **Leakage Removal** - Dropped `Credit_Score`, which almost determines the target.
3. **Feature Selection**
   - **VIF (Variance Inflation Factor)** - removed multicollinear numerical features, applied iteratively
   - **ANOVA (one-way)** - tested whether numerical features differ significantly across the four risk groups
   - **Chi-square test** - tested whether categorical features are significantly associated with `Approved_Flag`
4. **Encoding** - Ordinal encoding for `EDUCATION`, one-hot encoding for other categorical features
5. **Model Building** - Trained and compared three classifiers (see Models Evaluated section below)
6. **Hyperparameter Tuning** - Used `GridSearchCV` to tune XGBoost (`n_estimators`, `max_depth`, `learning_rate`)
7. **Evaluation** - Assessed models using accuracy, precision, recall, and F1-score per class, with attention to recall on the higher-risk classes, since missing a genuinely risky borrower is the costliest type of error for a lender
8. **Model Serving** - Saved the model and the preprocessing metadata with joblib, and served predictions through a FastAPI endpoint that applies exactly the same preprocessing as training
9. **Containerisation** - Packaged the API in a Docker image so it runs the same on any machine

## Models Evaluated
- Decision Tree
- Random Forest
- XGBoost

**Selected Model:** XGBoost (best-performing model, tuned with GridSearchCV)

## Key Insights
- Delinquency history, missed payments, and credit utilization emerged as strong predictors of risk category, as confirmed by ANOVA
- Several trade-line count features (e.g., `Total_TL`, `Tot_Active_TL`, `Tot_Closed_TL`) were highly collinear and required VIF-based filtering before modeling
- `Credit_Score` caused target leakage: about 99% accuracy with it, about 78% without it

## Model / API / Output
- **Model:** Tuned XGBoost multi-class classifier (`objective='multi:softmax'`, `num_class=4`)
- **API:** `POST /predict` accepts an Excel file of applicants and returns a risk category (P1-P4) for each; `GET /health` reports whether the model is loaded. Missing columns return a clear 400 error.
- **Web interface:** Streamlit page that uploads the file, calls the API, and shows a chart and table of predictions
- **Docker image:** `monikabarmola/credit-risk-api` on Docker Hub



## How to Run this Project?

**1. Run the API with Docker (recommended)**
```bash
docker run -p 8000:8000 monikabarmola/credit-risk-api
```
Or build it yourself:
```bash
git clone https://github.com/MonikaBarmola/credit-risk-prediction-api.git
cd credit-risk-prediction-api
docker build -t credit-risk-api .
docker run -p 8000:8000 credit-risk-api
```

**2. Or run it without Docker**
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**3. Try it**
Open `http://localhost:8000/docs`, choose `POST /predict`, upload `data/Test_Sample.xlsx` and click Execute.

**4. (Optional) Streamlit web interface**
```bash
pip install streamlit requests pandas openpyxl
streamlit run frontend/streamlit_app.py
```
Start the API first, then open `http://localhost:8501`.

**5. (Optional) Retrain the model**
```bash
pip install pandas numpy scikit-learn xgboost statsmodels scipy openpyxl joblib matplotlib
python src/credit_risk_prediction.py
```
This writes the model and its metadata to `model/`.

## Results & Conclusion

| Model | Accuracy |
|---|---|
| Decision Tree | 0.72 |
| Random Forest | 0.76 |
| **XGBoost (tuned)** | **0.78** |

The tuned XGBoost model was selected as the best-performing classifier for predicting applicant risk category, outperforming both Decision Tree and Random Forest. The model is served through a containerised API that checks its input and applies the same preprocessing as training, demonstrating a complete pipeline from raw bureau data to a usable risk prediction service. P3 recall is low and is the main limitation. `Test_Sample.xlsx` comes from the training data, so use it to check that the API works, not to judge accuracy.

## Future Work
- Add model explainability (e.g., SHAP values) so business users can understand why an applicant received a given risk category
- Add authentication to the API and deploy it to the cloud (e.g., AWS)
- Incorporate model monitoring to track prediction drift as new applicant data comes in over time