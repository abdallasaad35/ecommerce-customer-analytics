USE AbdallaRetail;
SELECT TOP 10 * FROM dbo.RetailLines WHERE Invoice='536365' ORDER BY SKU;
SELECT Period,NetPence/100.0 AS NetGBP,100.0*(NetPence-PriorPence)/NULLIF(PriorPence,0) AS GrowthPct FROM dbo.Monthly ORDER BY Period;
SELECT Segment,COUNT(*) Buyers,100.0*SUM(GrossPence)/SUM(SUM(GrossPence)) OVER() AS SharePct FROM dbo.RFM GROUP BY Segment;
SELECT FirstMonth,ActiveBuyers,CohortSize FROM dbo.Cohorts WHERE AgeMonths=1 ORDER BY FirstMonth;
SELECT SUM(ActiveBuyers) Returning,SUM(CohortSize) Eligible,100.0*SUM(ActiveBuyers)/SUM(CohortSize) AS ReturnPct FROM dbo.Cohorts WHERE AgeMonths=1;
SELECT TOP 10 SKU,NetPence/100.0 AS NetGBP FROM dbo.Products ORDER BY NetPence DESC,SKU;
