
import pandas as pd
from pathlib import Path

# Step 1: Locate the source file
input_file = Path("data/remittances/sbp_remittances.csv")

output_file = Path("data/remittances/sbp_remittances_clean.csv")

# Step 2: Read the original SBP dataset
df = pd.read_csv(input_file, encoding="utf-8-sig")

print("Original records:", len(df))

# Step 3: Select the total remittances series
df = df[
    df["Series Key"] == "TS_GP_BOP_WR_M.WR0010"
].copy()

print("Total remittance records:", len(df))

# Step 4: Check observation status and unit
if not df["Observation Status"].eq("Normal").all():
    raise ValueError("Abnormal observations found")

if not df["Unit"].eq("Million USD").all():
    raise ValueError("Unexpected remittance unit")

# Step 5: Select the required columns
df = df[["Observation Date", "Observation Value"]]

# Step 6: Rename columns
df = df.rename(columns={
    "Observation Date": "month",
    "Observation Value": "remittance_usd_million"
})

# Step 7: Convert dates
df["month"] = pd.to_datetime(
    df["month"],
    format="%d-%b-%Y",
    errors="raise"
)

# Convert to first day of each month
df["month"] = df["month"].dt.to_period("M").dt.to_timestamp()

# Step 8: Convert remittances to numeric values
df["remittance_usd_million"] = pd.to_numeric(
    df["remittance_usd_million"],
    errors="coerce"
)

# Step 9: Keep observations from January 2024
df = df[df["month"] >= "2024-01-01"].copy()

# Step 10: Validate cleaned records
if df.isnull().any().any():
    raise ValueError("Missing values found")

if df["month"].duplicated().any():
    raise ValueError("Duplicate months found")

if (df["remittance_usd_million"] <= 0).any():
    raise ValueError("Invalid remittance amounts found")

expected_months = pd.period_range(
    df["month"].min(),
    df["month"].max(),
    freq="M"
)

actual_months = df["month"].dt.to_period("M")

if len(expected_months.difference(actual_months)) > 0:
    raise ValueError("Missing monthly observations found")

# Step 11: Sort data
df = df.sort_values("month")

# Step 12: Format dates for CSV
df["month"] = df["month"].dt.strftime("%Y-%m-%d")

# Step 13: Save clean dataset
output_file.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_file, index=False)

print("\nCleaned dataset:")
print(df.tail(10).to_string(index=False))

print("\nTotal cleaned records:", len(df))
print("Saved to:", output_file)
print("Remittance cleaning completed successfully!")
