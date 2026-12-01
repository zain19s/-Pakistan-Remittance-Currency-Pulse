
import pyodbc
import pandas as pd
from pathlib import Path
from datetime import date
from decimal import Decimal

from validate_data import validate_exchange_rates

# 1. Database connection details
server = r".\SQLEXPRESS"
database = "PakistanCurrencyPipeline"

# 2. Find the installed SQL Server driver
drivers = pyodbc.drivers()

if "ODBC Driver 18 for SQL Server" in drivers:
    driver = "ODBC Driver 18 for SQL Server"
elif "ODBC Driver 17 for SQL Server" in drivers:
    driver = "ODBC Driver 17 for SQL Server"
else:
    raise RuntimeError("SQL Server ODBC driver not found")

# 3. Build connection string
connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

# 4. Read historical CSV data
file_path = Path("data/exchange_rates_history.csv")

if not file_path.exists():
    raise FileNotFoundError("Historical CSV file not found")

df = pd.read_csv(file_path, dtype={"date": str})

# 5. Validate each day's data
for rate_date, daily_df in df.groupby("date"):
    validate_exchange_rates(daily_df)

print("\nData ready for SQL Server:")
print(df)

# 6. SQL statement: update existing or insert new
sql_query = """
UPDATE dbo.ExchangeRates
SET RateToPKR = ?
WHERE RateDate = ? AND CurrencyCode = ?;

IF @@ROWCOUNT = 0
BEGIN
    INSERT INTO dbo.ExchangeRates
        (RateDate, CurrencyCode, RateToPKR)
    VALUES (?, ?, ?);
END;
"""

# 7. Connect and load records
connection = None

try:
    connection = pyodbc.connect(
        connection_string,
        timeout=10,
        autocommit=False
    )

    cursor = connection.cursor()

    for row in df.itertuples(index=False):
        rate_date = date.fromisoformat(row.date)
        currency = row.currency
        rate = Decimal(str(row.rate_to_pkr))

        cursor.execute(
            sql_query,
            rate,
            rate_date,
            currency,
            rate_date,
            currency,
            rate
        )

    # 8. Commit all changes together
    connection.commit()

    print("\nSQL Server loading completed successfully!")
    print("Records processed:", len(df))

except Exception as error:
    if connection is not None:
        connection.rollback()

    print("SQL Server loading failed!")
    print(error)
    raise

finally:
    if connection is not None:
        connection.close()
