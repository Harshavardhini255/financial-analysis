-- ============================================
-- Financial Performance Analysis - SQL Queries
-- ============================================

-- 1. Income Statement Overview
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(is_revenue / 1e6, 1) AS revenue_m,
    ROUND(is_.gross_profit / 1e6, 1) AS gross_profit_m,
    ROUND(is_.operating_income / 1e6, 1) AS operating_income_m,
    ROUND(is_.net_income / 1e6, 1) AS net_income_m,
    ROUND(is_.eps_diluted, 2) AS eps
FROM income_statement is_
JOIN fiscal_periods fp ON is_.period_id = fp.period_id
WHERE is_.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 2. Profitability Trend (Margins)
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(is_.gross_profit / is_.revenue * 100, 2) AS gross_margin_pct,
    ROUND(is_.operating_income / is_.revenue * 100, 2) AS operating_margin_pct,
    ROUND(is_.net_income / is_.revenue * 100, 2) AS net_margin_pct
FROM income_statement is_
JOIN fiscal_periods fp ON is_.period_id = fp.period_id
WHERE is_.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 3. Revenue Growth (YoY)
WITH yearly AS (
    SELECT
        fp.fiscal_year,
        SUM(is_.revenue) AS total_revenue
    FROM income_statement is_
    JOIN fiscal_periods fp ON is_.period_id = fp.period_id
    WHERE is_.company_id = 1
    GROUP BY fp.fiscal_year
)
SELECT
    curr.fiscal_year,
    ROUND(curr.total_revenue / 1e6, 1) AS revenue_m,
    ROUND((curr.total_revenue - prev.total_revenue) / prev.total_revenue * 100, 2) AS yoy_growth_pct
FROM yearly curr
LEFT JOIN yearly prev ON curr.fiscal_year = prev.fiscal_year + 1
ORDER BY curr.fiscal_year;

-- 4. Balance Sheet Health
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(bs.total_assets / 1e6, 1) AS total_assets_m,
    ROUND(bs.total_liabilities / 1e6, 1) AS total_liabilities_m,
    ROUND(bs.total_equity / 1e6, 1) AS total_equity_m,
    ROUND(bs.total_current_assets / bs.total_current_liabilities, 2) AS current_ratio,
    ROUND((bs.cash_and_equivalents + bs.accounts_receivable) / bs.total_current_liabilities, 2) AS quick_ratio,
    ROUND(bs.total_liabilities / bs.total_equity, 2) AS debt_to_equity
FROM balance_sheet bs
JOIN fiscal_periods fp ON bs.period_id = fp.period_id
WHERE bs.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 5. Cash Flow Analysis
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(cf.net_cash_operations / 1e6, 1) AS cash_from_ops_m,
    ROUND(cf.net_cash_investing / 1e6, 1) AS cash_from_investing_m,
    ROUND(cf.net_cash_financing / 1e6, 1) AS cash_from_financing_m,
    ROUND(cf.net_change_in_cash / 1e6, 1) AS net_change_m,
    ROUND(cf.capital_expenditures / 1e6, 1) AS capex_m
FROM cash_flow cf
JOIN fiscal_periods fp ON cf.period_id = fp.period_id
WHERE cf.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 6. Revenue by Segment
SELECT
    fp.fiscal_year,
    sr.segment_name,
    ROUND(SUM(sr.revenue) / 1e6, 1) AS revenue_m,
    ROUND(AVG(sr.gross_profit / sr.revenue * 100), 2) AS segment_margin_pct
FROM segment_revenue sr
JOIN fiscal_periods fp ON sr.period_id = fp.period_id
WHERE sr.company_id = 1
GROUP BY fp.fiscal_year, sr.segment_name
ORDER BY fp.fiscal_year, sr.segment_name;

-- 7. Revenue by Region
SELECT
    fp.fiscal_year,
    sr.region,
    ROUND(SUM(sr.revenue) / 1e6, 1) AS revenue_m,
    ROUND(SUM(sr.revenue) * 100.0 / SUM(SUM(sr.revenue)) OVER (PARTITION BY fp.fiscal_year), 1) AS revenue_share_pct
FROM segment_revenue sr
JOIN fiscal_periods fp ON sr.period_id = fp.period_id
WHERE sr.company_id = 1
GROUP BY fp.fiscal_year, sr.region
ORDER BY fp.fiscal_year, revenue_m DESC;

-- 8. Financial Ratios Trend
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(fr.gross_margin_pct, 2) AS gross_margin,
    ROUND(fr.operating_margin_pct, 2) AS op_margin,
    ROUND(fr.net_margin_pct, 2) AS net_margin,
    ROUND(fr.return_on_equity_pct, 2) AS roe,
    ROUND(fr.return_on_assets_pct, 2) AS roa,
    ROUND(fr.current_ratio, 2) AS current_ratio,
    ROUND(fr.debt_to_equity, 2) AS d_e,
    ROUND(fr.revenue_growth_pct, 2) AS rev_growth,
    ROUND(fr.net_income_growth_pct, 2) AS ni_growth
FROM financial_ratios fr
JOIN fiscal_periods fp ON fr.period_id = fp.period_id
WHERE fr.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 9. DuPont Analysis (ROE Decomposition)
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(is_.net_income / is_.revenue * 100, 2) AS net_margin_pct,
    ROUND(is_.revenue / bs.total_assets, 4) AS asset_turnover,
    ROUND(bs.total_assets / bs.total_equity, 4) AS equity_multiplier,
    ROUND((is_.net_income / is_.revenue) * (is_.revenue / bs.total_assets) * (bs.total_assets / bs.total_equity) * 100, 2) AS roe_dupont_pct
FROM income_statement is_
JOIN balance_sheet bs ON is_.company_id = bs.company_id AND is_.period_id = bs.period_id
JOIN fiscal_periods fp ON is_.period_id = fp.period_id
WHERE is_.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 10. Free Cash Flow
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(cf.net_cash_operations / 1e6, 1) AS operating_cf_m,
    ROUND(cf.capital_expenditures / 1e6, 1) AS capex_m,
    ROUND((cf.net_cash_operations - cf.capital_expenditures) / 1e6, 1) AS free_cash_flow_m,
    ROUND((cf.net_cash_operations - cf.capital_expenditures) / is_.revenue * 100, 2) AS fcf_margin_pct
FROM cash_flow cf
JOIN income_statement is_ ON cf.company_id = is_.company_id AND cf.period_id = is_.period_id
JOIN fiscal_periods fp ON cf.period_id = fp.period_id
WHERE cf.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 11. Revenue vs Expenses Waterfall
SELECT
    fp.fiscal_year,
    is_.revenue AS revenue,
    is_.cost_of_goods_sold AS cogs,
    is_.selling_expenses AS selling_exp,
    is_.general_admin_expenses AS ga_exp,
    is_.research_development AS rd_exp,
    is_.operating_income AS ebit,
    is_.interest_expense AS interest,
    is_.tax_expense AS tax,
    is_.net_income AS net_income
FROM income_statement is_
JOIN fiscal_periods fp ON is_.period_id = fp.period_id
WHERE is_.company_id = 1 AND fp.fiscal_quarter = 4
ORDER BY fp.fiscal_year;

-- 12. Top-Level KPIs (Latest Year)
SELECT
    ROUND(SUM(CASE WHEN fp.fiscal_year = 2025 THEN is_.revenue END) / 1e6, 1) AS revenue_2025_m,
    ROUND(SUM(CASE WHEN fp.fiscal_year = 2024 THEN is_.revenue END) / 1e6, 1) AS revenue_2024_m,
    ROUND((SUM(CASE WHEN fp.fiscal_year = 2025 THEN is_.revenue END) -
           SUM(CASE WHEN fp.fiscal_year = 2024 THEN is_.revenue END)) /
           SUM(CASE WHEN fp.fiscal_year = 2024 THEN is_.revenue END) * 100, 2) AS revenue_growth_pct,
    ROUND(SUM(CASE WHEN fp.fiscal_year = 2025 THEN is_.net_income END) / 1e6, 1) AS net_income_2025_m,
    ROUND(AVG(CASE WHEN fp.fiscal_year = 2025 THEN bs.total_assets END) / 1e6, 1) AS avg_assets_m,
    ROUND(AVG(CASE WHEN fp.fiscal_year = 2025 THEN bs.total_equity END) / 1e6, 1) AS avg_equity_m
FROM income_statement is_
JOIN fiscal_periods fp ON is_.period_id = fp.period_id
JOIN balance_sheet bs ON is_.company_id = bs.company_id AND is_.period_id = bs.period_id
WHERE is_.company_id = 1 AND fp.fiscal_year IN (2024, 2025);
