SELECT * FROM fund_master;

SELECT * FROM scheme_performance;

SELECT scheme_name, return_5yr_pct
FROM scheme_performance
ORDER BY return_5yr_pct DESC
LIMIT 10;

SELECT scheme_name, sharpe_ratio
FROM scheme_performance
ORDER BY sharpe_ratio DESC;

SELECT category,
AVG(return_5yr_pct)
FROM scheme_performance
GROUP BY category;

SELECT AVG(expense_ratio_pct)
FROM scheme_performance;

SELECT fund_house,
SUM(aum_crore)
FROM scheme_performance
GROUP BY fund_house;