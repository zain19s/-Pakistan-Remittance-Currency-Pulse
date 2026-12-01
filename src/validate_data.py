
import pandas as pd
from datetime import datetime, timezone

EXPECTED_CURRENCIES = {"USD", "GBP", "EUR", "SAR", "AED"}

def validate_exchange_rates(df):

    print("\nStarting data validation...")

    # 1. Check required columns
    required_columns = {"date", "currency", "rate_to_pkr"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Required columns are missing")

    # 2. Check number of records
    if len(df) != 5:
        raise ValueError("Expected exactly 5 records")

    # 3. Check missing values
    if df[list(required_columns)].isna().any().any():
        raise ValueError("Missing values detected")

    # 4. Check currency codes
    if set(df["currency"]) != EXPECTED_CURRENCIES:
        raise ValueError("Unexpected or missing currencies")

    # 5. Check positive numeric rates
    rates = pd.to_numeric(df["rate_to_pkr"], errors="coerce")

    if not rates.notna().all() or not (rates > 0).all():
        raise ValueError("Invalid exchange rates detected")

    # 6. Check duplicate records
    if df.duplicated(subset=["date", "currency"]).any():
        raise ValueError("Duplicate records detected")

    # 7. Check date format
    dates = pd.to_datetime(
        df["date"],
        format="%Y-%m-%d",
        errors="coerce",
        utc=True
    )

    if dates.isna().any():
        raise ValueError("Invalid date format detected")

    if (dates > pd.Timestamp.now(tz="UTC")).any():
        raise ValueError("Future dates detected")

    print("All validation checks passed!")

    return True
