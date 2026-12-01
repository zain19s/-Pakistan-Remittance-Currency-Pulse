# Pakistan Remittance & Currency Pulse Pipeline

A Python-based financial data engineering project that extracts, cleans, validates, transforms, and analyzes Pakistani Rupee (PKR) exchange rates alongside historical workers' remittance data from Pakistan.

## Project Overview

This project demonstrates an end-to-end Extract, Transform, Load (ETL) pipeline using real-world financial data.

It combines exchange rates against five major international currencies with historical monthly remittance statistics published by the State Bank of Pakistan (SBP).

The project is developed for educational and portfolio purposes to demonstrate practical data engineering skills.

## Business Problem

**How do changes in the Pakistani Rupee's exchange rate compare with trends in overseas workers' remittances to Pakistan?**

The pipeline helps investigate:

- Historical PKR exchange-rate movements.
- Monthly remittance trends.
- Month-over-month changes in financial indicators.
- Relationships between exchange-rate changes and remittance inflows.
- Data completeness and quality.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development |
| pandas | Data cleaning, processing, and transformation |
| requests | API consumption |
| Microsoft SQL Server | Relational data storage |
| pyodbc | Python-to-SQL Server connectivity |
| SQL | Aggregation, joins, and financial analysis |
| Git | Version control |
| GitHub | Project hosting |
| GitHub Actions | Planned daily cloud automation |

## Data Sources

### 1. ExchangeRate-API

Provides current exchange-rate snapshots used to calculate PKR values against five currencies:

- USD — United States Dollar
- GBP — British Pound
- EUR — Euro
- SAR — Saudi Riyal
- AED — United Arab Emirates Dirham

Source: https://www.exchangerate-api.com/

### 2. Frankfurter API

Provides historical foreign-exchange reference-rate observations for comparing currency movements over time.

Source: https://frankfurter.dev/

### 3. State Bank of Pakistan — EasyData

Provides historical monthly workers' remittance statistics.

The project uses the total workers' remittances series:

`TS_GP_BOP_WR_M.WR0010`

Source: https://easydata.sbp.org.pk/

**Note:** SBP historical remittance data is currently supplied through a manually downloaded CSV snapshot. No authenticated SBP API integration is used.

## ETL Pipeline Architecture

**Step 1 — Extract**

Retrieve current and historical exchange rates from public APIs and read historical SBP remittance data.

**Step 2 — Transform**

Use pandas to standardize column names, convert currencies into PKR, normalize dates, and aggregate exchange rates by month.

**Step 3 — Validate**

Check missing values, invalid dates, incorrect currency codes, nonpositive financial values, and duplicate observations.

**Step 4 — Load**

Load validated observations into Microsoft SQL Server using parameterized queries and transaction handling.

**Step 5 — Analyze**

Combine monthly exchange-rate summaries with remittance figures and calculate month-over-month percentage changes.

**Step 6 — Export**

Generate an analysis-ready CSV dataset for further reporting and exploration.

## Database Structure

The SQL Server database is named:

`PakistanCurrencyPipeline`

Main database objects include:

- `dbo.ExchangeRates` — Recent exchange-rate observations.
- `dbo.HistoricalExchangeRates` — Historical exchange-rate data.
- `dbo.MonthlyRemittances` — Monthly remittance statistics.
- `dbo.MonthlyHistoricalRates` — Monthly historical exchange-rate aggregation view.
- `dbo.RemittanceCurrencyAnalysis` — Merged financial analysis view.

Database constraints help prevent duplicate records and invalid financial values.

## Project Features

- API-based currency extraction.
- Historical exchange-rate backfilling.
- Pandas-based data cleaning.
- Data validation and automated tests.
- Duplicate prevention through upsert operations.
- SQL Server transaction management.
- Monthly time-series aggregation.
- SQL window functions for month-over-month analysis.
- Logging and error reporting.
- Analysis-ready CSV generation.

## Installation and Local Setup

### Prerequisites

- Python
- SQL Server
- SQL Server Management Studio (SSMS)
- Microsoft ODBC Driver for SQL Server
- Git

### 1. Clone the repository

Use the repository's HTTPS URL:

```bash
git clone https://github.com/zain19s/-Pakistan-Remittance-Currency-Pulse.git
```

### 2. Open the project folder

```bash
cd -- -Pakistan-Remittance-Currency-Pulse
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure SQL Server

Create a SQL Server database named:

`PakistanCurrencyPipeline`

Create the required tables, constraints, and views using the SQL schema described in the project.

The current local development configuration uses:

`.\SQLEXPRESS`

Users with different SQL Server instances must adapt the connection settings.

### 7. Supply historical SBP data

Place the historical remittance CSV in:

`data/remittances/sbp_remittances_raw.csv`

The raw dataset is not included in the initial public repository.

### 8. Run the ETL pipeline

```bash
python main.py
```

The local pipeline extracts current exchange rates, processes the historical SBP snapshot, and loads the results into SQL Server.

Historical exchange-rate backfilling and analysis export are available through their respective Python scripts.

## Data Validation

Data quality checks include:

- Required-column verification.
- Missing-value detection.
- Positive exchange-rate checks.
- Valid currency-code verification.
- Duplicate date-currency detection.
- Monthly date-format validation.
- Duplicate remittance-month detection.
- Historical observation coverage checks.

Automated tests verify selected validation scenarios.

## Financial Analysis

The project supports questions including:

1. Which months recorded the highest remittance inflows?
2. How did remittances change month over month?
3. How did USD, GBP, EUR, SAR, and AED move against PKR?
4. How do currency movements compare with remittance trends?
5. Are there missing or incomplete financial observations?

SQL analysis queries are maintained in the `sql` directory.

Any relationships observed between exchange rates and remittances are interpreted as associations, not evidence of causation.

## Current Limitations

- The SQL Server database runs locally.
- SBP remittance data is a historical CSV snapshot.
- Official SBP API authentication is intentionally not used.
- Full GitHub Actions automation is still being configured.
- Exchange-rate providers may use different reference-rate methodologies.
- Historical data and database initialization need to be configured when reproducing the project on another computer.

## Planned Improvements

- Daily exchange-rate automation using GitHub Actions.
- Persistent versioned exchange-rate exports.
- Improved automated data quality reports.
- Reproducible database initialization scripts.
- Additional financial visualizations.
- Improved documentation and automated test coverage.

## Project Purpose

This project was created to develop practical skills in:

- Data Engineering
- Python ETL Pipelines
- SQL Server
- API Integration
- Financial Data Processing
- Data Validation
- Version Control
- Workflow Automation

## Disclaimer

This project is for educational and portfolio purposes only.

Financial datasets belong to their respective providers. Any redistribution must comply with the applicable source terms.

The results are intended for exploratory analysis and should not be treated as financial or investment advice.