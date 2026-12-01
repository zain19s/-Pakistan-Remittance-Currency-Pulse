
USE PakistanCurrencyPipeline;
GO

CREATE OR ALTER VIEW dbo.MonthlyHistoricalRates
AS
SELECT
    DATEFROMPARTS(
        YEAR(RateDate),
        MONTH(RateDate),
        1
    ) AS RateMonth,

    CurrencyCode,

    CAST(
        AVG(RateToPKR)
        AS DECIMAL(18,4)
    ) AS AverageRateToPKR,

    MIN(RateToPKR) AS MinimumRateToPKR,

    MAX(RateToPKR) AS MaximumRateToPKR,

    COUNT(*) AS ObservedDays

FROM dbo.HistoricalExchangeRates

GROUP BY
    YEAR(RateDate),
    MONTH(RateDate),
    CurrencyCode;
GO
