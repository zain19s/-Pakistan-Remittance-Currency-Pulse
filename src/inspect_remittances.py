
import pandas as pd
from pathlib import Path

file_path = Path("data/remittances/sbp_remittances.csv")

if not file_path.exists():
    raise FileNotFoundError(
        f"File not found: {file_path}"
    )

# Read the original CSV
df = pd.read_csv(
    file_path,
    sep=None,
    engine="python",
    encoding="utf-8-sig"
)

print("\n===== FIRST 10 ROWS =====")
print(df.head(10).to_string(index=False))

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== DATASET SHAPE =====")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== LAST 5 ROWS =====")
print(df.tail(5).to_string(index=False))

print("\nInspection completed!")
