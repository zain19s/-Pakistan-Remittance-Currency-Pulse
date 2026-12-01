
import pandas as pd
import pyodbc
from pathlib import Path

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

connection = pyodbc.connect(connection_string)

try:
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            AnalysisMonth,
            CurrencyCode,
            AverageRateToPKR,
            MinimumRateToPKR,
            MaximumRateToPKR,
            ObservedDays,
            RemittanceUSDMillion,
            ExchangeRateChangePct,
            RemittanceChangePct
        FROM dbo.RemittanceCurrencyAnalysis
        ORDER BY AnalysisMonth, CurrencyCode
    """)

    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

    df = pd.DataFrame.from_records(
        [tuple(row) for row in rows],
        columns=columns
    )

finally:
    connection.close()

if df.empty:
    raise ValueError("Merged dataset contains no records")

if df.duplicated(
    subset=["AnalysisMonth", "CurrencyCode"]
).any():
    raise ValueError("Duplicate merged records")

output_folder = Path("data/processed")
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "remittance_currency_analysis.csv"

df.to_csv(output_file, index=False)

print("Merged dataset exported successfully!")
print("Total records:", len(df))
print("File:", output_file)

