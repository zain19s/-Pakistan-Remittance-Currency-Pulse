
-- Pakistan Remittance & Currency Pulse Pipeline
-- SQL Server database initialization

USE master;
GO

IF DB_ID('PakistanCurrencyPipeline') IS NULL
BEGIN
    CREATE DATABASE PakistanCurrencyPipeline;
END;
GO

USE PakistanCurrencyPipeline;
GO

-- 1. Daily exchange rates
IF OBJECT_ID('dbo.ExchangeRates', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.ExchangeRates
    (
        RateID INT IDENTITY(1,1) PRIMARY KEY,
        RateDate DATE NOT NULL,
        CurrencyCode VARCHAR(3) NOT NULL,
        RateToPKR DECIMAL(18,4) NOT NULL,
        InsertedAt DATETIME2 NOT NULL
            DEFAULT SYSUTCDATETIME(),

        CONSTRAINT UQ_ExchangeRates_DateCurrency
            UNIQUE (RateDate, CurrencyCode),

        CONSTRAINT CK_ExchangeRates_Positive
            CHECK (RateToPKR > 0)
    );
END;
GO

-- 2. Historical exchange rates
IF OBJECT_ID('dbo.HistoricalExchangeRates', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.HistoricalExchangeRates
    (
        HistoricalRateID INT IDENTITY(1,1) PRIMARY KEY,
        RateDate DATE NOT NULL,
        CurrencyCode VARCHAR(3) NOT NULL,
        RateToPKR DECIMAL(18,4) NOT NULL,
        SourceName VARCHAR(50) NOT NULL
            DEFAULT 'Frankfurter',
        InsertedAt DATETIME2 NOT NULL
            DEFAULT SYSUTCDATETIME(),

        CONSTRAINT UQ_HistoricalRate
            UNIQUE (RateDate, CurrencyCode),

        CONSTRAINT CK_HistoricalRatePositive
            CHECK (RateToPKR > 0),

        CONSTRAINT CK_HistoricalCurrency
            CHECK (CurrencyCode IN
                ('USD', 'GBP', 'EUR', 'SAR', 'AED'))
    );
END;
GO

-- 3. Monthly remittances
IF OBJECT_ID('dbo.MonthlyRemittances', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.MonthlyRemittances
    (
        RemittanceID INT IDENTITY(1,1) PRIMARY KEY,
        RemittanceMonth DATE NOT NULL,
        RemittanceUSDMillion DECIMAL(20,6) NOT NULL,
        InsertedAt DATETIME2 NOT NULL
            DEFAULT SYSUTCDATETIME(),

        CONSTRAINT UQ_RemittanceMonth
            UNIQUE (RemittanceMonth),

        CONSTRAINT CK_RemittancePositive
            CHECK (RemittanceUSDMillion > 0)
    );
END;
GO

PRINT 'Database tables initialized successfully.';
