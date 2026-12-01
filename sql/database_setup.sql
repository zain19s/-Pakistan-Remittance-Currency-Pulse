
-- ============================================
-- Pakistan Remittance & Currency Pulse
-- Database Initialization
-- ============================================

USE master;
GO

IF DB_ID('PakistanCurrencyPipeline') IS NULL
BEGIN
    CREATE DATABASE PakistanCurrencyPipeline;
END;
GO

USE PakistanCurrencyPipeline;
GO

-- 1. Daily Exchange Rates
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

-- 2. Historical Exchange Rates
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
            CHECK (
                CurrencyCode IN
                ('USD', 'GBP', 'EUR', 'SAR', 'AED')
            )
    );
END;
GO

-- 3. Monthly Remittances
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


-- 4. Monthly Recent Exchange Rates
CREATE OR ALTER VIEW dbo.MonthlyExchangeRates
AS
SELECT
    DATEFROMPARTS(
        YEAR(RateDate),
        MONTH(RateDate),
        1
    ) AS RateMonth,

    CurrencyCode,

    CAST(AVG(RateToPKR) AS DECIMAL(18,4))
        AS AverageRateToPKR,

    MIN(RateToPKR) AS MinimumRateToPKR,
    MAX(RateToPKR) AS MaximumRateToPKR,

    COUNT(*) AS ObservedDays

FROM dbo.ExchangeRates

GROUP BY
    YEAR(RateDate),
    MONTH(RateDate),
    CurrencyCode;
GO

-- 5. Monthly Historical Exchange Rates
CREATE OR ALTER VIEW dbo.MonthlyHistoricalRates
AS
SELECT
    DATEFROMPARTS(
        YEAR(RateDate),
        MONTH(RateDate),
        1
    ) AS RateMonth,

    CurrencyCode,

    CAST(AVG(RateToPKR) AS DECIMAL(18,4))
        AS AverageRateToPKR,

    MIN(RateToPKR) AS MinimumRateToPKR,
    MAX(RateToPKR) AS MaximumRateToPKR,

    COUNT(*) AS ObservedDays

FROM dbo.HistoricalExchangeRates

GROUP BY
    YEAR(RateDate),
    MONTH(RateDate),
    CurrencyCode;
GO

-- ============================================
-- 6. Final Remittance & Currency Analysis View
-- ============================================

CREATE OR ALTER VIEW dbo.RemittanceCurrencyAnalysis
AS

WITH ExchangeData AS
(
    SELECT
        RateMonth,
        CurrencyCode,
        AverageRateToPKR,
        MinimumRateToPKR,
        MaximumRateToPKR,
        ObservedDays,

        LAG(AverageRateToPKR) OVER (
            PARTITION BY CurrencyCode
            ORDER BY RateMonth
        ) AS PreviousRate,

        LAG(RateMonth) OVER (
            PARTITION BY CurrencyCode
            ORDER BY RateMonth
        ) AS PreviousRateMonth

    FROM dbo.MonthlyHistoricalRates
),

RemittanceData AS
(
    SELECT
        RemittanceMonth,
        RemittanceUSDMillion,

        LAG(RemittanceUSDMillion) OVER (
            ORDER BY RemittanceMonth
        ) AS PreviousRemittance,

        LAG(RemittanceMonth) OVER (
            ORDER BY RemittanceMonth
        ) AS PreviousRemittanceMonth

    FROM dbo.MonthlyRemittances
)

SELECT
    e.RateMonth AS AnalysisMonth,
    e.CurrencyCode,
    e.AverageRateToPKR,
    e.MinimumRateToPKR,
    e.MaximumRateToPKR,
    e.ObservedDays,
    r.RemittanceUSDMillion,

    -- Monthly exchange-rate percentage change
    CASE
        WHEN e.PreviousRateMonth =
             DATEADD(MONTH, -1, e.RateMonth)
             AND e.PreviousRate > 0
        THEN CAST(
            (e.AverageRateToPKR - e.PreviousRate)
            * 100.0 / e.PreviousRate
            AS DECIMAL(12,4)
        )
        ELSE NULL
    END AS ExchangeRateChangePct,

    -- Monthly remittance percentage change
    CASE
        WHEN r.PreviousRemittanceMonth =
             DATEADD(MONTH, -1, r.RemittanceMonth)
             AND r.PreviousRemittance > 0
        THEN CAST(
            (r.RemittanceUSDMillion - r.PreviousRemittance)
            * 100.0 / r.PreviousRemittance
            AS DECIMAL(12,4)
        )
        ELSE NULL
    END AS RemittanceChangePct

FROM ExchangeData e

INNER JOIN RemittanceData r
    ON e.RateMonth = r.RemittanceMonth;
GO
