IF DB_ID('AbdallaRetail') IS NULL CREATE DATABASE AbdallaRetail;
GO
USE AbdallaRetail;
GO
IF OBJECT_ID('dbo.RetailLines') IS NULL
CREATE TABLE dbo.RetailLines(
 Invoice varchar(20) NOT NULL, SKU varchar(20) NOT NULL, SoldOn date NOT NULL,
 Buyer int NOT NULL, Units int NOT NULL, Pence bigint NOT NULL);
GO
CREATE OR ALTER VIEW dbo.RFM AS
WITH customers AS (
 SELECT Buyer,DATEDIFF(day,MAX(SoldOn),'20111201') AS DaysSince,
 COUNT(DISTINCT Invoice) AS Orders,SUM(Pence) AS GrossPence
 FROM dbo.RetailLines WHERE Buyer>0 AND Units>0 GROUP BY Buyer
)
SELECT *,CASE
 WHEN DaysSince<=60 AND Orders>=4 AND GrossPence>=100000 THEN 'Champions'
 WHEN DaysSince>90 AND Orders>=2 THEN 'At risk'
 WHEN Orders=1 AND DaysSince<=60 THEN 'Recent single'
 WHEN Orders=1 THEN 'Older single'
 ELSE 'Other repeat' END AS Segment FROM customers;
GO
CREATE OR ALTER VIEW dbo.Cohorts AS
WITH visits AS (
 SELECT DISTINCT Buyer,DATEFROMPARTS(YEAR(SoldOn),MONTH(SoldOn),1) AS M
 FROM dbo.RetailLines WHERE Buyer>0 AND Units>0
), tagged AS (
 SELECT *,MIN(M) OVER(PARTITION BY Buyer) AS FirstMonth FROM visits
), counts AS (
 SELECT FirstMonth,DATEDIFF(month,FirstMonth,M) AS AgeMonths,COUNT(*) AS ActiveBuyers
 FROM tagged GROUP BY FirstMonth,M
)
SELECT *,MAX(CASE WHEN AgeMonths=0 THEN ActiveBuyers END)
 OVER(PARTITION BY FirstMonth) AS CohortSize FROM counts;
GO
CREATE OR ALTER VIEW dbo.Monthly AS
WITH totals AS (
 SELECT CONVERT(char(7),SoldOn,126) AS Period,
 SUM(IIF(Units>0,Pence,0)) AS GrossPence,
 SUM(IIF(Units<0,-Pence,0)) AS CreditPence,SUM(Pence) AS NetPence,
 COUNT(DISTINCT CASE WHEN Units>0 THEN Invoice END) AS Orders
 FROM dbo.RetailLines GROUP BY CONVERT(char(7),SoldOn,126)
)
SELECT *,LAG(NetPence) OVER(ORDER BY Period) AS PriorPence FROM totals;
GO
CREATE OR ALTER VIEW dbo.Products AS
SELECT SKU, SUM(Pence) AS NetPence,SUM(IIF(Units>0,Units,0)) AS UnitsSold,
SUM(IIF(Units<0,-Pence,0)) AS CreditPence FROM dbo.RetailLines GROUP BY SKU;
GO
