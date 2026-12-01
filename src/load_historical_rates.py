
import csv
import pyodbc

from pathlib import Path
from datetime import date
from decimal import Decimal, InvalidOperation

# STEP 1: Locate the historical CSV
file_path = Path(
    "data/historical/historical_exchange_rates.csv"
)

if not file_path.exists():
    raise FileNotFoundError(
        f"Historical CSV not found: {file_path}"
    )

# STEP 2: Read the CSV
with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    required_columns = {
        "date", "currency", "rate_to_pkr"
    }

    if not required_columns.issubset(reader.fieldnames or []):
        raise ValueError("Missing required CSV columns")

    rows = list(reader)

print("Historical records found:", len(rows))

# STEP 3: Validate all records
currencies = {"USD", "GBP", "EUR", "SAR", "AED"}
seen = set()
daily_currencies = {}
validated_rows = []

for row in rows:
    rate_date = date.fromisoformat(row["date"])
    currency = row["currency"].strip()

    try:
        rate = Decimal(row["rate_to_pkr"])
    except (InvalidOperation, TypeError):
        raise ValueError("Invalid numeric exchange rate")

    if currency not in currencies:
        raise ValueError(f"Unexpected currency: {currency}")

    if not rate.is_finite() or rate <= 0:
        raise ValueError("Invalid exchange rate")

    if rate.as_tuple().exponent < -4:
        raise ValueError("Rate has more than 4 decimal places")

    if not date(2024, 1, 1) <= rate_date <= date(2026, 10, 31):
        raise ValueError("Date outside backfill period")

    key = (rate_date, currency)

    if key in seen:
        raise ValueError(f"Duplicate record: {key}")

    seen.add(key)

    daily_currencies.setdefault(rate_date, set()).add(currency)

    validated_rows.append((rate_date, currency, rate))

if not validated_rows:
    raise ValueError("Historical file is empty")

for day, codes in daily_currencies.items():
    if codes != currencies:
        raise ValueError(f"Incomplete currency set for {day}")

print("All historical records validated!")

# STEP 4: Connect to SQL Server
drivers = pyodbc.drivers()

if "ODBC Driver 18 for SQL Server" in drivers:
    driver = "ODBC Driver 18 for SQL Server"
elif "ODBC Driver 17 for SQL Server" in drivers:
    driver = "ODBC Driver 17 for SQL Server"
else:
    raise RuntimeError("SQL Server ODBC driver not found")

connection_string = (
    f"DRIVER={{{driver}}};"
    r"SERVER=.\SQLEXPRESS;"
    "DATABASE=PakistanCurrencyPipeline;"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

# STEP 5: Insert or update historical records
sql_query = """
UPDATE dbo.HistoricalExchangeRates
WITH (UPDLOCK, SERIALIZABLE)
SET RateToPKR = ?, SourceName = 'Frankfurter'
WHERE RateDate = ? AND CurrencyCode = ?;

IF @@ROWCOUNT = 0
BEGIN
    INSERT INTO dbo.HistoricalExchangeRates
        (RateDate, CurrencyCode, RateToPKR, SourceName)
    VALUES (?, ?, ?, 'Frankfurter');
END;
"""

connection = None

try:
    connection = pyodbc.connect(
        connection_string,
        timeout=15,
        autocommit=False
    )

    cursor = connection.cursor()

    for rate_date, currency, rate in validated_rows:
        cursor.execute(
            sql_query,
            rate,
            rate_date,
            currency,
            rate_date,
            currency,
            rate
        )

    connection.commit()

    print("\nHistorical rates loaded successfully!")
    print("Records processed:", len(validated_rows))

except Exception:
    if connection is not None:
        connection.rollback()
    raise

finally:
    if connection is not None:
        connection.close()
