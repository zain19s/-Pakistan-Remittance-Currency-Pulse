
import pyodbc

# Replace this with your actual SSMS server name
server = r".\SQLEXPRESS"

database = "PakistanCurrencyPipeline"

drivers = pyodbc.drivers()

if "ODBC Driver 18 for SQL Server" in drivers:
    driver = "ODBC Driver 18 for SQL Server"
elif "ODBC Driver 17 for SQL Server" in drivers:
    driver = "ODBC Driver 17 for SQL Server"
else:
    raise RuntimeError("SQL Server ODBC driver not installed")

connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

try:
    connection = pyodbc.connect(
        connection_string,
        timeout=10
    )

    cursor = connection.cursor()

    cursor.execute("SELECT DB_NAME(), @@SERVERNAME")

    result = cursor.fetchone()

    print("SQL Server connection successful!")
    print("Database:", result[0])
    print("Server:", result[1])

    connection.close()

except pyodbc.Error as error:
    print("Connection failed!")
    print(error)
    raise
