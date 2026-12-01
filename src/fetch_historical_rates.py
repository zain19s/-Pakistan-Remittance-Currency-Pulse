
import requests
import pandas as pd
from io import StringIO
from pathlib import Path

# Historical period matching our SBP dataset
START_DATE = "2024-01-01"
END_DATE = "2026-10-31"

# Currency symbols
CURRENCIES = ["USD", "GBP", "EUR", "SAR", "AED"]

# Historical API
API_URL = "https://api.frankfurter.dev/v2/rates.csv"

params = {
    "from": START_DATE,
    "to": END_DATE,
    "base": "USD",
    "quotes": "PKR,GBP,EUR,SAR,AED"
}

print("Downloading historical exchange rates...")

response = requests.get(
    API_URL,
    params=params,
    timeout=90
)

response.raise_for_status()

# Read the response as a CSV
raw_df = pd.read_csv(
    StringIO(response.text),
    dtype={"date": str, "base": str, "quote": str}
)

print("API columns:", raw_df.columns.tolist())
print("Raw observations:", len(raw_df))

# Verify the expected API format
required_columns = {"date", "base", "quote", "rate"}

if not required_columns.issubset(raw_df.columns):
    raise ValueError("Unexpected historical API columns")

if raw_df.empty:
    raise ValueError("Historical API returned no data")

if not raw_df["base"].eq("USD").all():
    raise ValueError("Unexpected base currency")

# Validate rates before transformation
raw_df["rate"] = pd.to_numeric(
    raw_df["rate"],
    errors="coerce"
)

if raw_df["rate"].isna().any():
    raise ValueError("Missing or invalid rates")

if (raw_df["rate"] <= 0).any():
    raise ValueError("Zero or negative exchange rate")

if raw_df.duplicated(subset=["date", "quote"]).any():
    raise ValueError("Duplicate date-currency records")

# Convert long API data into one row per date
wide_df = raw_df.pivot(
    index="date",
    columns="quote",
    values="rate"
)

required_quotes = {"PKR", "GBP", "EUR", "SAR", "AED"}

if not required_quotes.issubset(wide_df.columns):
    raise ValueError("Required currency quotes missing")

# Some reference dates may have incomplete rates
complete_df = wide_df.dropna(
    subset=list(required_quotes)
)

print("Complete observation dates:", len(complete_df))
print(
    "Excluded incomplete dates:",
    len(wide_df) - len(complete_df)
)

if complete_df.empty:
    raise ValueError("No complete historical observations")

# Convert currencies into PKR per currency
records = []

for observation_date, row in complete_df.iterrows():

    pkr_per_usd = row["PKR"]

    for currency in CURRENCIES:

        if currency == "USD":
            converted_rate = pkr_per_usd
        else:
            converted_rate = (
                pkr_per_usd / row[currency]
            )

        records.append({
            "date": observation_date,
            "currency": currency,
            "rate_to_pkr": round(converted_rate, 4)
        })

# Create the final DataFrame
df = pd.DataFrame(records)

# Validate the final dataset
df["date"] = pd.to_datetime(
    df["date"],
    format="%Y-%m-%d",
    errors="raise"
)

if df["rate_to_pkr"].isna().any():
    raise ValueError("Missing converted rates")

if (df["rate_to_pkr"] <= 0).any():
    raise ValueError("Invalid converted rates")

if df.duplicated(subset=["date", "currency"]).any():
    raise ValueError("Duplicate historical records")

if not df.groupby("date")["currency"].nunique().eq(5).all():
    raise ValueError("Incomplete currency observations")

df = df.sort_values(["date", "currency"])
df["date"] = df["date"].dt.strftime("%Y-%m-%d")

# Save the historical dataset
output_folder = Path("data/historical")
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "historical_exchange_rates.csv"

df.to_csv(output_file, index=False)

print("\nHistorical data preview:")
print(df.head(10).to_string(index=False))

print("\nFirst date:", df["date"].min())
print("Last date:", df["date"].max())
print("Total records:", len(df))

print("\nHistorical exchange rates saved successfully!")
print("File:", output_file)
