
# Pakistan Remittance & Currency Pulse Pipeline

A financial data engineering portfolio project that extracts,
cleans, validates, stores, and analyzes Pakistani Rupee (PKR)
exchange rates alongside Pakistan's overseas workers'
remittance statistics.

## Project Objective

How do PKR exchange-rate movements compare with monthly
workers' remittance inflows into Pakistan?

The project demonstrates practical ETL development using
Python, pandas, SQL Server, financial data sources,
data quality checks, and GitHub Actions.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and pipeline orchestration |
| pandas | Data cleaning and transformation |
| requests | REST API consumption |
| SQL Server | Local relational data storage |
| pyodbc | Python-to-SQL Server connectivity |
| Git | Version control |
| GitHub Actions | Scheduled exchange-rate collection |

## Data Sources

### 1. ExchangeRate-API
https://www.exchangerate-api.com/

Used for the latest PKR exchange-rate observations
against USD, GBP, EUR, SAR, and AED.

### 2. Frankfurter
https://frankfurter.dev/

Used for historical exchange-rate backfilling,
covering January 2024 through October 2026.

Historical reference rates may differ from the latest
rates provided by ExchangeRate-API.

### 3. State Bank of Pakistan (SBP)
https://easydata.sbp.org.pk/

Historical monthly workers' remittance statistics
obtained from an official SBP EasyData CSV export.

The SBP source is a manually downloaded snapshot,
not an automatically refreshed API feed.

## Pipeline Architecture

### Local ETL pipeline

ExchangeRate-API + Historical CSV
              |
              v
       Python Extraction
              |
              v
     pandas Transformation
              |
              v
       Data Validation
              |
              v
       Microsoft SQL Server
              |
              v
     Monthly Aggregation
              |
              v
   Join with SBP Remittances
              |
              v
    Analysis-Ready CSV Output

### GitHub Actions pipeline

Scheduled GitHub Workflow
              |
              v
       ExchangeRate-API
              |
              v
     Python Validation
              |
              v
    Historical CSV Update
              |
              v
     Git Commit to GitHub

The cloud workflow is independent of the local SQL Server.

## Project Features

- Exchange-rate extraction using REST APIs
- Historical exchange-rate backfilling
- Currency conversion to PKR
- Data cleaning and standardization
- Missing-value and duplicate detection
- Positive-rate and date validation
- SQL Server tables with data constraints
- Insert/update operations for incremental loading
- Historical exchange-rate aggregation
- Monthly remittance and exchange-rate joins
- Month-over-month percentage changes
- Logging and automated tests
- Scheduled cloud exchange-rate collection

## Local Installation

### Requirements

- Python
- Microsoft SQL Server
- SQL Server Management Studio (SSMS)
- Microsoft ODBC Driver for SQL Server

### 1. Clone the repository

git clone https://github.com/zain19s/-Pakistan-Remittance-Currency-Pulse.git

cd -Pakistan-Remittance-Currency-Pulse

### 2. Create the virtual environment

python -m venv .venv

### 3. Activate the environment (Windows PowerShell)

.venv\Scripts\Activate.ps1

### 4. Install dependencies

python -m pip install -r requirements.txt

### 5. Initialize SQL Server

Execute the scripts in SSMS in this order:

1. sql/01_create_database.sql
2. sql/02_create_monthly_view.sql
3. sql/03_create_analysis_view.sql

The database is named:

PakistanCurrencyPipeline

### 6. Configure your SQL Server instance

Local development scripts currently use:

.\SQLEXPRESS

Update the server configuration if your SQL Server
instance has a different name.

Windows Authentication is used for local connections.

### 7. Supply the SBP remittance CSV

Place the official SBP EasyData long-format export at:

data/remittances/sbp_remittances_raw.csv

Raw data files are excluded from Git.

### 8. Run the local pipeline

python main.py

The current orchestration performs exchange-rate extraction,
SQL Server loading, and processing of the supplied SBP CSV.

Historical backfill and analytical CSV export use separate
scripts.

### 9. Run validation tests

python -m unittest discover -s tests -v

## Database Design

The local SQL Server database includes:

- dbo.ExchangeRates
- dbo.HistoricalExchangeRates
- dbo.MonthlyRemittances

Analytical views include:

- dbo.MonthlyHistoricalRates
- dbo.RemittanceCurrencyAnalysis

## Analysis Questions

1. Which months recorded the highest remittance inflows?
2. How did monthly remittances change over time?
3. How did USD, GBP, EUR, SAR, and AED move against PKR?
4. How did exchange-rate changes compare with remittance changes?
5. How complete are the monthly observations?

See:

sql/financial_analysis.sql

## Automation

The GitHub Actions workflow runs the latest
exchange-rate extraction on a daily schedule.

The workflow:

1. Installs Python dependencies
2. Retrieves exchange rates
3. Validates and transforms the observations
4. Updates a version-controlled CSV
5. Commits changes when new observations are available

Historical SBP remittance statistics are not automatically
refreshed.

## Data Quality

Validation includes:

- Required columns
- Expected currency codes
- Missing observations
- Invalid numeric values
- Nonpositive exchange rates
- Duplicate date-currency records
- Invalid dates
- Monthly observation coverage

## Limitations

- SQL Server processing currently runs locally.
- The SBP dataset is a historical snapshot.
- The cloud workflow updates exchange rates only.
- Exchange-rate sources use different methodologies.
- Reference-rate observations may omit weekends or holidays.
- Observed associations do not establish causation.

## Security

- No API credentials are required for the public
  exchange-rate endpoints used here.
- Local databases and logs are excluded from Git.
- Environment files and private credentials are ignored.
- Local SQL Server is not exposed to the internet.

## Intended Use

Educational and portfolio demonstration only.

Financial data remains attributable to its respective
original providers.
