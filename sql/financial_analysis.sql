
USE PakistanCurrencyPipeline;
GO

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


SELECT TOP 20 *
FROM dbo.RemittanceCurrencyAnalysis
ORDER BY AnalysisMonth, CurrencyCode;

SELECT
    COUNT(*) AS TotalRecords,
    COUNT(DISTINCT AnalysisMonth) AS TotalMonths,
    COUNT(DISTINCT CurrencyCode) AS TotalCurrencies,
    MIN(AnalysisMonth) AS FirstMonth,
    MAX(AnalysisMonth) AS LastMonth
FROM dbo.RemittanceCurrencyAnalysis;

SELECT
    AnalysisMonth,
    CurrencyCode,
    COUNT(*) AS RecordCount
FROM dbo.RemittanceCurrencyAnalysis
GROUP BY AnalysisMonth, CurrencyCode
HAVING COUNT(*) > 1;

SELECT *
FROM dbo.RemittanceCurrencyAnalysis
WHERE AverageRateToPKR IS NULL
   OR RemittanceUSDMillion IS NULL;

   SELECT TOP 10
    AnalysisMonth,
    RemittanceUSDMillion,
    AverageRateToPKR AS AverageUSDToPKR,
    ObservedDays
FROM dbo.RemittanceCurrencyAnalysis
WHERE CurrencyCode = 'USD'
ORDER BY RemittanceUSDMillion DESC;




USE PakistanCurrencyPipeline;
GO

-- Top 10 months by total remittances
SELECT TOP 10
    AnalysisMonth,
    RemittanceUSDMillion
FROM dbo.RemittanceCurrencyAnalysis
WHERE CurrencyCode = 'USD'
ORDER BY RemittanceUSDMillion DESC;


-- Monthly remittance growth
SELECT
    AnalysisMonth,
    RemittanceUSDMillion,
    RemittanceChangePct
FROM dbo.RemittanceCurrencyAnalysis
WHERE CurrencyCode = 'USD'
ORDER BY AnalysisMonth;



-- Currency movements against PKR
SELECT
    AnalysisMonth,
    CurrencyCode,
    AverageRateToPKR,
    ExchangeRateChangePct
FROM dbo.RemittanceCurrencyAnalysis
ORDER BY AnalysisMonth, CurrencyCode;


-- Compare USD exchange rate and remittance changes
SELECT
    AnalysisMonth,
    AverageRateToPKR AS USDToPKR,
    ExchangeRateChangePct,
    RemittanceUSDMillion,
    RemittanceChangePct
FROM dbo.RemittanceCurrencyAnalysis
WHERE CurrencyCode = 'USD'
ORDER BY AnalysisMonth;


-- Data quality summary
SELECT
    COUNT(*) AS TotalRecords,
    COUNT(DISTINCT AnalysisMonth) AS TotalMonths,
    COUNT(DISTINCT CurrencyCode) AS TotalCurrencies,
    MIN(AnalysisMonth) AS FirstMonth,
    MAX(AnalysisMonth) AS LastMonth,
    MIN(ObservedDays) AS MinimumObservedDays,
    MAX(ObservedDays) AS MaximumObservedDays,
    SUM(
        CASE
            WHEN AverageRateToPKR IS NULL
              OR RemittanceUSDMillion IS NULL
            THEN 1 ELSE 0
        END
    ) AS MissingRequiredValues
FROM dbo.RemittanceCurrencyAnalysis;

