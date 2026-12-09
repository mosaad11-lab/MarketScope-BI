"""Prepare the Marketing Campaign dataset for MarketScope BI."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_FILE = DATA_DIR / "marketing_data_raw.csv"
CLEAN_FILE = DATA_DIR / "marketing_data_clean.csv"
REPORT_FILE = DATA_DIR / "data_quality_report.txt"

SPENDING_COLS = [
    "MntWines", "MntFruits", "MntMeatProducts",
    "MntFishProducts", "MntSweetProducts", "MntGoldProds"
]
PURCHASE_COLS = [
    "NumDealsPurchases", "NumWebPurchases",
    "NumCatalogPurchases", "NumStorePurchases"
]
CAMPAIGN_COLS = [
    "AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3",
    "AcceptedCmp4", "AcceptedCmp5"
]

def prepare_data() -> pd.DataFrame:
    df = pd.read_csv(RAW_FILE)
    original_rows = len(df)
    df.columns = df.columns.str.strip()
    df = df.drop_duplicates().copy()

    # Normalize text fields while preserving the source categories.
    for col in ["Education", "Marital_Status", "Country"]:
        df[col] = df[col].astype("string").str.strip()

    df["Dt_Customer"] = pd.to_datetime(df["Dt_Customer"], errors="coerce")
    numeric_cols = [
        "Year_Birth", "Income", "Kidhome", "Teenhome", "Recency",
        *SPENDING_COLS, *PURCHASE_COLS, "NumWebVisitsMonth",
        *CAMPAIGN_COLS, "Response", "Complain"
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # A value of 666666 is an implausible income outlier in this dataset.
    invalid_income = df["Income"] > 200000
    income_missing_before = int(df["Income"].isna().sum())
    income_outliers = int(invalid_income.sum())
    df.loc[invalid_income, "Income"] = np.nan

    # Impute income by education group; use the overall median as fallback.
    overall_income_median = df["Income"].median()
    education_medians = df.groupby("Education", dropna=False)["Income"].transform("median")
    df["Income"] = df["Income"].fillna(education_medians).fillna(overall_income_median)

    # Use 2014 as the reference year because the supplied customer cohort
    # and enrollment dates end in 2014; avoid using the current system year.
    df["Age"] = 2014 - df["Year_Birth"]
    invalid_age = (df["Age"] < 18) | (df["Age"] > 100)
    invalid_age_count = int(invalid_age.sum())
    df.loc[invalid_age, "Age"] = np.nan

    df["Total_Spending"] = df[SPENDING_COLS].fillna(0).sum(axis=1)
    df["Total_Purchases"] = df[PURCHASE_COLS].fillna(0).sum(axis=1)
    df["Total_Campaign_Accepted"] = df[CAMPAIGN_COLS].fillna(0).sum(axis=1)
    df["Has_Children"] = (df["Kidhome"].fillna(0) + df["Teenhome"].fillna(0)) > 0
    df["Age_Group"] = pd.cut(
        df["Age"],
        bins=[17, 29, 39, 49, 59, 69, 100],
        labels=["18–29", "30–39", "40–49", "50–59", "60–69", "70+"],
        include_lowest=True
    ).astype("string").fillna("Unknown")
    df["Income_Band"] = pd.cut(
        df["Income"],
        bins=[-np.inf, 30000, 50000, 70000, np.inf],
        labels=["Under 30K", "30K–50K", "50K–70K", "70K+"]
    ).astype("string")

    df.to_csv(CLEAN_FILE, index=False)

    report = [
        "MarketScope BI — Data Quality Report",
        "====================================",
        f"Rows in source: {original_rows}",
        f"Rows after duplicate removal: {len(df)}",
        f"Duplicate rows removed: {original_rows - len(df)}",
        f"Missing income values before treatment: {income_missing_before}",
        f"Implausible income values (>200,000) set missing: {income_outliers}",
        "Income treatment: median by Education, then overall median fallback.",
        f"Invalid age values excluded from Age analytics: {invalid_age_count}",
        "Age reference year: 2014 (aligned to the supplied dataset period).",
        f"Rows in clean output: {len(df)}",
        f"Columns in clean output: {len(df.columns)}",
    ]
    REPORT_FILE.write_text("\n".join(report), encoding="utf-8")
    return df

if __name__ == "__main__":
    result = prepare_data()
    print(f"Saved {len(result):,} rows to {CLEAN_FILE}")
