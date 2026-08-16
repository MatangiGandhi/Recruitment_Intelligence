/* =====================================================================
   ZesTechinc Recruitment Platform — Power BI-Ready SQL Server Views
   =====================================================================
   Run this script against your Microsoft SQL Server database (after
   `python manage.py migrate` with DB_ENGINE=mssql has created the base
   tables) to create a set of reporting views. Point Power BI Desktop's
   "Get Data > SQL Server" (Import mode) at these views rather than the
   raw application tables — they're pre-joined, pre-labelled, and safe
   to reshape/rename in Power BI without touching the live schema.

   Table names below follow Django's default naming (db_table set
   explicitly in each model — see apps/*/models.py) so this script will
   match the schema exactly after migration.
   ===================================================================== */

-- ---------------------------------------------------------------------
-- 1. Recruitment Funnel — one row per candidate, funnel-ready
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_RecruitmentFunnel AS
SELECT
    c.id                                AS CandidateID,
    c.name                              AS CandidateName,
    c.cv_status                         AS CVStatus,
    c.source                            AS CandidateSource,
    c.date_assigned                     AS DateAssigned,
    fh.name                             AS FreelancerHRName,
    cc.name                             AS ClientCompanyName,
    jr.title                            AS RoleApplied,
    p.status                            AS PlacementStatus
FROM candidates_candidate c
LEFT JOIN freelancers_freelancerhr fh ON fh.id = c.freelancer_hr_id
LEFT JOIN clients_clientcompany cc    ON cc.id = c.client_company_id
LEFT JOIN jobs_jobrole jr             ON jr.id = c.job_role_id
LEFT JOIN placements_placement p      ON p.candidate_id = c.id;
GO

-- ---------------------------------------------------------------------
-- 2. CV Status Summary — counts per CV status, for a funnel/bar chart
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_CVStatusSummary AS
SELECT cv_status AS CVStatus, COUNT(*) AS CandidateCount
FROM candidates_candidate
GROUP BY cv_status;
GO

-- ---------------------------------------------------------------------
-- 3. Placement Analysis — placement outcome joined to client/role/date
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_PlacementAnalysis AS
SELECT
    p.id                AS PlacementID,
    c.id                AS CandidateID,
    c.name              AS CandidateName,
    p.status            AS PlacementStatus,
    p.placement_date    AS PlacementDate,
    c.date_assigned     AS DateAssigned,
    cc.name             AS ClientCompanyName,
    jr.title            AS RoleApplied,
    fh.name             AS FreelancerHRName
FROM placements_placement p
JOIN candidates_candidate c        ON c.id = p.candidate_id
LEFT JOIN clients_clientcompany cc ON cc.id = c.client_company_id
LEFT JOIN jobs_jobrole jr          ON jr.id = c.job_role_id
LEFT JOIN freelancers_freelancerhr fh ON fh.id = c.freelancer_hr_id;
GO

-- ---------------------------------------------------------------------
-- 4. Role-wise Performance
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_RoleWisePerformance AS
SELECT
    jr.title AS RoleTitle,
    COUNT(c.id) AS TotalCandidates,
    SUM(CASE WHEN p.status = 'PLACED' THEN 1 ELSE 0 END) AS TotalPlaced,
    CAST(SUM(CASE WHEN p.status = 'PLACED' THEN 1 ELSE 0 END) AS FLOAT)
        / NULLIF(COUNT(c.id), 0) * 100 AS PlacementRatePct
FROM jobs_jobrole jr
LEFT JOIN candidates_candidate c   ON c.job_role_id = jr.id
LEFT JOIN placements_placement p   ON p.candidate_id = c.id
GROUP BY jr.title;
GO

-- ---------------------------------------------------------------------
-- 5. Freelancer HR Performance
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_FreelancerHRPerformance AS
SELECT
    fh.name AS FreelancerHRName,
    COUNT(c.id) AS TotalCandidates,
    SUM(CASE WHEN p.status = 'PLACED' THEN 1 ELSE 0 END) AS TotalPlaced,
    CAST(SUM(CASE WHEN p.status = 'PLACED' THEN 1 ELSE 0 END) AS FLOAT)
        / NULLIF(COUNT(c.id), 0) * 100 AS PlacementRatePct,
    SUM(ft.freelancer_remuneration) AS TotalRemunerationEarned
FROM freelancers_freelancerhr fh
LEFT JOIN candidates_candidate c        ON c.freelancer_hr_id = fh.id
LEFT JOIN placements_placement p        ON p.candidate_id = c.id
LEFT JOIN placements_financialtransaction ft ON ft.candidate_id = c.id
GROUP BY fh.name;
GO

-- ---------------------------------------------------------------------
-- 6. Client Analysis
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_ClientAnalysis AS
SELECT
    cc.name AS ClientCompanyName,
    COUNT(c.id) AS TotalCandidates,
    SUM(CASE WHEN p.status = 'PLACED' THEN 1 ELSE 0 END) AS TotalPlaced,
    SUM(ft.amount_charged_to_company) AS TotalAmountCharged
FROM clients_clientcompany cc
LEFT JOIN candidates_candidate c        ON c.client_company_id = cc.id
LEFT JOIN placements_placement p        ON p.candidate_id = c.id
LEFT JOIN placements_financialtransaction ft ON ft.candidate_id = c.id
GROUP BY cc.name;
GO

-- ---------------------------------------------------------------------
-- 7. Financial Analysis — full money ledger, one row per candidate
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_FinancialAnalysis AS
SELECT
    c.id                            AS CandidateID,
    c.name                          AS CandidateName,
    cc.name                         AS ClientCompanyName,
    fh.name                         AS FreelancerHRName,
    c.date_assigned                 AS DateAssigned,
    ft.amount_charged_to_company    AS AmountCharged,
    ft.candidate_payment            AS CandidatePayment,
    ft.freelancer_remuneration      AS FreelancerRemuneration,
    ft.net_amount_retained          AS NetRetained
FROM placements_financialtransaction ft
JOIN candidates_candidate c        ON c.id = ft.candidate_id
LEFT JOIN clients_clientcompany cc ON cc.id = c.client_company_id
LEFT JOIN freelancers_freelancerhr fh ON fh.id = c.freelancer_hr_id;
GO

-- ---------------------------------------------------------------------
-- 8. Date Dimension — for Power BI's built-in time-intelligence
--    (candidates only span the source Excel date range; extend the
--    @StartDate/@EndDate below if you add data outside that range)
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW vw_DateDimension AS
WITH DateRange AS (
    SELECT MIN(date_assigned) AS MinDate, MAX(date_assigned) AS MaxDate
    FROM candidates_candidate WHERE date_assigned IS NOT NULL
),
Dates AS (
    SELECT MinDate AS TheDate FROM DateRange
    UNION ALL
    SELECT DATEADD(DAY, 1, TheDate) FROM Dates, DateRange WHERE TheDate < MaxDate
)
SELECT
    TheDate                          AS [Date],
    YEAR(TheDate)                    AS [Year],
    MONTH(TheDate)                   AS [Month],
    DATENAME(MONTH, TheDate)         AS MonthName,
    DAY(TheDate)                     AS [Day],
    DATENAME(WEEKDAY, TheDate)       AS WeekdayName
FROM Dates
OPTION (MAXRECURSION 366);
GO

/* =====================================================================
   Connecting Power BI Desktop:
   1. Home > Get Data > SQL Server.
   2. Server: your DB_HOST (from .env). Database: DB_NAME.
   3. Data Connectivity mode: Import.
   4. Select the vw_* views above (not the raw app tables).
   5. Build relationships in Power BI's model view using CandidateID /
      matching name fields, or flatten further in Power Query as needed.
   6. Recommended measures: Placement Rate = DIVIDE([Total Placed],
      [Total Candidates]); Net Margin = SUM(NetRetained) /
      SUM(AmountCharged).
   ===================================================================== */
