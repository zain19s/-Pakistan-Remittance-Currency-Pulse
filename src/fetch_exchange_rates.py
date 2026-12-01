
import requests
import pandas as pd
from datetime import datetime, timezone
from pathlib import Path
from validate_data import validate_exchange_rates

url = "https://open.er-api.com/v6/latest/USD"

response = requests.get(url, timeout=15)
response.raise_for_status()

data = response.json()

if data.get("result") != "success":
    raise ValueError("API request was unsuccessful")

if data.get("base_code") != "USD":
    raise ValueError("Unexpected base currency")

rates = data["rates"]
currencies = ["USD", "GBP", "EUR", "SAR", "AED"]

update_date = datetime.fromtimestamp(
    data["time_last_update_unix"],
    tz=timezone.utc
).date()

pkr_rate = rates["PKR"]

records = []

for currency in currencies:
    rate = rates[currency]

    if not isinstance(rate, (int, float)) or rate <= 0:
        raise ValueError(f"Invalid rate for {currency}")

    converted_rate = pkr_rate / rate

    records.append({
        "date": str(update_date),
        "currency": currency,
        "rate_to_pkr": round(converted_rate, 4)
    })

new_df = pd.DataFrame(records)
validate_exchange_rates(new_df)

# Validate the new data
if new_df.isnull().values.any():
    raise ValueError("Missing values found")

if new_df.duplicated(subset=["date", "currency"]).any():
    raise ValueError("Duplicate records in API data")

# Locate our CSV files
data_folder = Path("data")
data_folder.mkdir(exist_ok=True)

latest_file = data_folder / "exchange_rates.csv"
history_file = data_folder / "exchange_rates_history.csv"

# Check whether historical data exists
if history_file.exists():
    old_df = pd.read_csv(history_file, dtype={"date": str})
    combined_df = pd.concat(
        [old_df, new_df],
        ignore_index=True
    )
else:
    combined_df = new_df.copy()

# Remove duplicates using date and currency
combined_df = combined_df.drop_duplicates(
    subset=["date", "currency"],
    keep="last"
)

# Sort records
combined_df = combined_df.sort_values(
    by=["date", "currency"]
)

# Save the latest snapshot and history
new_df.to_csv(latest_file, index=False)
combined_df.to_csv(history_file, index=False)

print("\nLatest exchange rates:")
print(new_df)

print("\nHistorical data:")
print(combined_df)

print("\nTotal historical records:", len(combined_df))
print("Pipeline completed successfully!")
