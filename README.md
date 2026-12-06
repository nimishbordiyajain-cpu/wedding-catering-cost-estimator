# Wedding Catering Cost Estimator

Machine Learning Fundamentals — Case Study 121
Module IV — Supervised Learning: Regression

## Contents
- `wedding_bookings.csv`: 500 synthetic bookings
- `catering_cost_model.joblib`: fitted Scikit-learn Pipeline
- `model_metadata.json`: feature names, tier mapping, data range and evaluation metadata
- `app.py`: Streamlit quote estimator
- `requirements.txt`: required packages
- `model_evaluation.txt`: test metrics
- `screenshots/`: illustrative menu-tier preview images (not live screenshots)

## Reproducibility
Dataset generation seed: 42
With month: MAE ₹85.88; R² 0.9071
Without month: MAE ₹84.58; R² 0.9058

## Run locally
1. `python -m pip install -r requirements.txt`
2. `streamlit run app.py`
3. Capture genuine app screenshots for Basic, Standard and Premium menu tiers.

The dataset is synthetic, as permitted by the assignment. Model predictions are illustrative and are not real market quotes.
