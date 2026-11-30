-- Exploratory analysis in SQL (run with DuckDB via src/sql_eda.py).
-- Each query is separated by a line starting with "-- name:".

-- name: overall_default_rate
SELECT COUNT(*) AS customers,
       SUM("default") AS defaults,
       ROUND(AVG("default") * 100, 2) AS default_rate_pct
FROM credit;

-- name: default_by_credit_limit_band
SELECT CASE
         WHEN credit_limit < 50000  THEN '1. < 50k'
         WHEN credit_limit < 150000 THEN '2. 50k - 150k'
         WHEN credit_limit < 300000 THEN '3. 150k - 300k'
         ELSE '4. 300k +'
       END AS limit_band,
       COUNT(*) AS customers,
       ROUND(AVG("default") * 100, 2) AS default_rate_pct
FROM credit
GROUP BY limit_band
ORDER BY limit_band;

-- name: default_by_latest_repayment_status
-- pay_sep: -2/-1/0 = paid on time or no balance, 1 = 1 month late, 2 = 2 months late, ...
SELECT LEAST(pay_sep, 4) AS months_late_sep_capped,
       COUNT(*) AS customers,
       ROUND(AVG("default") * 100, 2) AS default_rate_pct
FROM credit
GROUP BY months_late_sep_capped
ORDER BY months_late_sep_capped;

-- name: default_by_education
SELECT CASE education WHEN 1 THEN 'Graduate school' WHEN 2 THEN 'University'
                      WHEN 3 THEN 'High school' ELSE 'Others' END AS education_level,
       COUNT(*) AS customers,
       ROUND(AVG("default") * 100, 2) AS default_rate_pct
FROM credit
GROUP BY education_level
ORDER BY default_rate_pct DESC;

-- name: default_by_age_band
SELECT CASE WHEN age < 30 THEN '1. 21-29' WHEN age < 40 THEN '2. 30-39'
            WHEN age < 50 THEN '3. 40-49' ELSE '4. 50+' END AS age_band,
       COUNT(*) AS customers,
       ROUND(AVG("default") * 100, 2) AS default_rate_pct
FROM credit
GROUP BY age_band
ORDER BY age_band;

-- name: utilisation_vs_default
-- Customers using most of their limit are riskier.
SELECT CASE WHEN bill_sep * 1.0 / credit_limit < 0.3 THEN '1. < 30%'
            WHEN bill_sep * 1.0 / credit_limit < 0.7 THEN '2. 30% - 70%'
            WHEN bill_sep * 1.0 / credit_limit < 1.0 THEN '3. 70% - 100%'
            ELSE '4. over limit' END AS utilisation_band,
       COUNT(*) AS customers,
       ROUND(AVG("default") * 100, 2) AS default_rate_pct
FROM credit
GROUP BY utilisation_band
ORDER BY utilisation_band;
