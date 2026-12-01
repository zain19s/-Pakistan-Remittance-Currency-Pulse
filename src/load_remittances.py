
import pandas as pd
import pyodbc

from pathlib import Path
from datetime import date
from decimal import Decimal

# STEP 1: Database connection details
server = r".\SQLEXPRESS"
database = "PakistanCurrencyPipeline"

drivers = pyodbc.drivers()

if "ODBC Driver 18 for SQL Server" in drivers:
    driver = "ODBC Driver 18 for SQL Server"
elif "ODBC Driver 17 for SQL Server" in drivers:
    driver = "ODBC Driver 17 for SQL Server"
else:
    raise RuntimeError("SQL Server ODBC driver not found")

connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

# STEP 2: Find the cleaned CSV file
file_path = Path("data/remittances/sbp_remittances_clean.csv")

if not file_path.exists():
    raise FileNotFoundError(f"File not found: {file_path}")

# STEP 3: Read the data
df = pd.read_csv(file_path, dtype={"month": str})

print("Total records found:", len(df))

# STEP 4: Validate before loading
required_columns = {
    "month",
    "remittance_usd_million"
}

if not required_columns.issubset(df.columns):
    raise ValueError("Required columns are missing")

if df.empty:
    raise ValueError("The CSV file is empty")

if df.isnull().any().any():
    raise ValueError("Missing values detected")

if df["month"].duplicated().any():
    raise ValueError("Duplicate months detected")

dates = pd.to_datetime(
    df["month"],
    format="%Y-%m-%d",
    errors="raise"
)

if (dates.dt.day != 1).any():
    raise ValueError("Month must be represented by its first day")

amounts = pd.to_numeric(
    df["remittance_usd_million"],
    errors="coerce"
)

if amounts.isna().any() or (amounts <= 0).any():
    raise ValueError("Invalid remittance amounts")

print("Data validation passed!")

# STEP 5: Update existing rows or insert new rows
sql_query = """
UPDATE dbo.MonthlyRemittances WITH (UPDLOCK, SERIALIZABLE)
SET RemittanceUSDMillion = ?
WHERE RemittanceMonth = ?;

IF @@ROWCOUNT = 0
BEGIN
    INSERT INTO dbo.MonthlyRemittances
        (RemittanceMonth, RemittanceUSDMillion)
    VALUES (?, ?);
END;
"""

# STEP 6: Connect to SQL Server
connection = None

try:
    connection = pyodbc.connect(
        connection_string,
        timeout=10,
        autocommit=False
    )

    cursor = connection.cursor()

    for row in df.itertuples(index=False):
        month = date.fromisoformat(row.month)

        amount = Decimal(
            str(row.remittance_usd_million)
        )

        cursor.execute(
            sql_query,
            amount,
            month,
            month,
            amount
        )

    # Save all changes
    connection.commit()

    print("Remittances loaded successfully!")
    print("Records processed:", len(df))

except Exception as error:
    if connection is not None:
        connection.rollback()

    print("Database loading failed:", error)
    raise

finally:
    if connection is not None:
        connection.close()
