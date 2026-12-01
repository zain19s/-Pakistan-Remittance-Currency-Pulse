
import pandas as pd
from pathlib import Path

# Latest API-generated exchange rates
latest_file = Path("data/exchange_rates.csv")

# Permanent history stored in GitHub
history_file = Path("exports/exchange_rates_daily.csv")

required_columns = [
    "date",
    "currency",
    "rate_to_pkr"
]

expected_currencies = {
    "USD", "GBP", "EUR", "SAR", "AED"
}

# Read latest rates
if not latest_file.exists():
    raise FileNotFoundError("Latest exchange rates not found")

new_df = pd.read_csv(latest_file, dtype={"date": str})

if list(new_df.columns) != required_columns:
    raise ValueError("Unexpected columns")

if len(new_df) != 5:
    raise ValueError("Expected five currency records")

if set(new_df["currency"]) != expected_currencies:
    raise ValueError("Incorrect currency set")

if new_df.isna().any().any():
    raise ValueError("Missing values found")

# Validate dates
dates = pd.to_datetime(
    new_df["date"],
    format="%Y-%m-%d",
    errors="raise",
    utc=True
)

if dates.nunique() != 1:
    raise ValueError("Expected one date per snapshot")

if (dates > pd.Timestamp.now(tz="UTC")).any():
    raise ValueError("Future observation date detected")

# Validate exchange rates
new_df["rate_to_pkr"] = pd.to_numeric(
    new_df["rate_to_pkr"],
    errors="raise"
)

if not new_df["rate_to_pkr"].gt(0).all():
    raise ValueError("Invalid exchange rate")

# Create the exports folder
history_file.parent.mkdir(
    parents=True,
    exist_ok=True
)

# Load previous history
if history_file.exists():
    old_df = pd.read_csv(
        history_file,
        dtype={"date": str}
    )

    if list(old_df.columns) != required_columns:
        raise ValueError("Invalid history columns")

    if old_df.isna().any().any():
        raise ValueError("Missing historical values")

    if not old_df["currency"].isin(expected_currencies).all():
        raise ValueError("Invalid historical currency")

    old_df["rate_to_pkr"] = pd.to_numeric(
        old_df["rate_to_pkr"],
        errors="raise"
    )

    if not old_df["rate_to_pkr"].gt(0).all():
        raise ValueError("Invalid historical rates")

    pd.to_datetime(
        old_df["date"],
        format="%Y-%m-%d",
        errors="raise",
        utc=True
    )

    if old_df.duplicated(["date", "currency"]).any():
        raise ValueError("Existing history contains duplicates")

    combined = pd.concat(
        [old_df, new_df],
        ignore_index=True
    )
else:
    combined = new_df.copy()

# Retain the latest value for the same date and currency
combined = combined.drop_duplicates(
    subset=["date", "currency"],
    keep="last"
)

combined = combined.sort_values(
    ["date", "currency"]
).reset_index(drop=True)

combined.to_csv(
    history_file,
    index=False
)

print("Portfolio exchange-rate history updated!")
print("Total records:", len(combined))
print("Dates:", combined["date"].nunique())
print("Saved to:", history_file)
