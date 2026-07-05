-- ============================================
-- Enhanced Financial Analysis Queries
-- ============================================

-- 1. Expense Ratio Trend (COGS, R&D, SG&A as % of Revenue)
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(is_.cost_of_goods_sold / is_.revenue * 100, 2) AS cogs_pct,
    ROUND(is_.research_development / is_.revenue * 100, 2) AS rd_pct,
    ROUND((is_.selling_expenses + is_.general_admin_expenses) / is_.revenue * 100, 2) AS sga_pct,
    ROUND(is_.total_operating_expenses / is_.revenue * 100, 2) AS total_opex_pct
FROM income_statement is_
JOIN fiscal_periods fp ON is_.period_id = fp.period_id
WHERE is_.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 2. Expense Growth Rates (YoY)
WITH yearly_expense AS (
    SELECT
        fp.fiscal_year,
        SUM(is_.cost_of_goods_sold) AS cogs,
        SUM(is_.research_development) AS rd,
        SUM(is_.selling_expenses) AS selling,
        SUM(is_.general_admin_expenses) AS ga
    FROM income_statement is_
    JOIN fiscal_periods fp ON is_.period_id = fp.period_id
    WHERE is_.company_id = 1
    GROUP BY fp.fiscal_year
)
SELECT
    curr.fiscal_year,
    ROUND((curr.cogs - prev.cogs) / prev.cogs * 100, 2) AS cogs_growth_pct,
    ROUND((curr.rd - prev.rd) / prev.rd * 100, 2) AS rd_growth_pct,
    ROUND((curr.selling - prev.selling) / prev.selling * 100, 2) AS selling_growth_pct,
    ROUND((curr.ga - prev.ga) / prev.ga * 100, 2) AS ga_growth_pct
FROM yearly_expense curr
LEFT JOIN yearly_expense prev ON curr.fiscal_year = prev.fiscal_year + 1
ORDER BY curr.fiscal_year;

-- 3. Asset Efficiency (Capex, Depreciation, Turnover)
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(cf.capital_expenditures / 1e6, 2) AS capex_m,
    ROUND(cf.depreciation_amortization / 1e6, 2) AS depreciation_m,
    ROUND(is_.revenue / bs.property_plant_equipment, 4) AS ppe_turnover,
    ROUND(is_.revenue / bs.total_assets, 4) AS asset_turnover,
    ROUND(ABS(cf.capital_expenditures) / cf.depreciation_amortization, 2) AS capex_to_depr,
    ROUND(ABS(cf.capital_expenditures) / is_.revenue * 100, 2) AS capex_pct_revenue
FROM cash_flow cf
JOIN balance_sheet bs ON cf.company_id = bs.company_id AND cf.period_id = bs.period_id
JOIN income_statement is_ ON cf.company_id = is_.company_id AND cf.period_id = is_.period_id
JOIN fiscal_periods fp ON cf.period_id = fp.period_id
WHERE cf.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 4. Working Capital & Turnover Ratios
SELECT
    fp.fiscal_year,
    fp.fiscal_quarter,
    ROUND(is_.revenue / bs.accounts_receivable, 2) AS ar_turnover,
    ROUND(is_.cost_of_goods_sold / bs.inventory, 2) AS inventory_turnover,
    ROUND(is_.cost_of_goods_sold / bs.accounts_payable, 2) AS ap_turnover,
    ROUND(365 / (is_.revenue / NULLIF(bs.accounts_receivable, 0)), 0) AS dso_days,
    ROUND(365 / (is_.cost_of_goods_sold / NULLIF(bs.inventory, 0)), 0) AS dio_days,
    ROUND(365 / (is_.cost_of_goods_sold / NULLIF(bs.accounts_payable, 0)), 0) AS dpo_days,
    ROUND((365 / (is_.revenue / bs.accounts_receivable)) +
          (365 / (is_.cost_of_goods_sold / bs.inventory)) -
          (365 / (is_.cost_of_goods_sold / bs.accounts_payable)), 0) AS cash_conversion_cycle,
    ROUND(bs.total_current_assets - bs.total_current_liabilities, 2) AS working_capital,
    ROUND(is_.revenue / NULLIF(bs.total_current_assets - bs.total_current_liabilities, 0), 2) AS wc_turnover
FROM income_statement is_
JOIN balance_sheet bs ON is_.company_id = bs.company_id AND is_.period_id = bs.period_id
JOIN fiscal_periods fp ON is_.period_id = fp.period_id
WHERE is_.company_id = 1
ORDER BY fp.fiscal_year, fp.fiscal_quarter;

-- 5. Revenue & Net Income CAGR by Segment
WITH seg_first_last AS (
    SELECT
        sr.segment_name,
        FIRST_VALUE(sr.revenue) OVER (PARTITION BY sr.segment_name ORDER BY fp.fiscal_year) AS first_rev,
        LAST_VALUE(sr.revenue) OVER (PARTITION BY sr.segment_name ORDER BY fp.fiscal_year
            ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS last_rev,
        FIRST_VALUE(fp.fiscal_year) OVER (PARTITION BY sr.segment_name ORDER BY fp.fiscal_year) AS first_yr,
        LAST_VALUE(fp.fiscal_year) OVER (PARTITION BY sr.segment_name ORDER BY fp.fiscal_year
            ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS last_yr
    FROM segment_revenue sr
    JOIN fiscal_periods fp ON sr.period_id = fp.period_id
    WHERE sr.company_id = 1
)
SELECT DISTINCT
    segment_name,
    ROUND(first_rev / 1e6, 1) AS first_revenue_m,
    ROUND(last_rev / 1e6, 1) AS last_revenue_m,
    ROUND((POWER(last_rev / NULLIF(first_rev, 0), 1.0 / NULLIF(last_yr - first_yr, 0)) - 1) * 100, 2) AS cagr_pct
FROM seg_first_last
ORDER BY cagr_pct DESC;

-- 6. TTM (Trailing Twelve Months) Growth
WITH quarterly AS (
    SELECT
        fp.fiscal_year,
        fp.fiscal_quarter,
        fp.quarter_label,
        SUM(is_.revenue) OVER (ORDER BY fp.fiscal_year, fp.fiscal_quarter
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW) AS ttm_revenue,
        SUM(is_.net_income) OVER (ORDER BY fp.fiscal_year, fp.fiscal_quarter
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW) AS ttm_net_income,
        LAG(SUM(is_.revenue) OVER (ORDER BY fp.fiscal_year, fp.fiscal_quarter
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 4)
            OVER (ORDER BY fp.fiscal_year, fp.fiscal_quarter) AS ttm_revenue_ly
    FROM income_statement is_
    JOIN fiscal_periods fp ON is_.period_id = fp.period_id
    WHERE is_.company_id = 1
)
SELECT
    fiscal_year,
    fiscal_quarter,
    quarter_label,
    ROUND(ttm_revenue / 1e6, 1) AS ttm_revenue_m,
    ROUND((ttm_revenue - ttm_revenue_ly) / NULLIF(ttm_revenue_ly, 0) * 100, 2) AS ttm_rev_growth_pct
FROM quarterly
WHERE ttm_revenue_ly IS NOT NULL
ORDER BY fiscal_year, fiscal_quarter;

-- 7. Same-Quarter YoY Comparison
SELECT
    curr.fiscal_year,
    curr.fiscal_quarter,
    ROUND(curr.revenue / 1e6, 1) AS current_rev_m,
    ROUND(prev.revenue / 1e6, 1) AS prior_year_rev_m,
    ROUND((curr.revenue - prev.revenue) / prev.revenue * 100, 2) AS yoy_growth_pct
FROM income_statement curr
JOIN income_statement prev ON curr.company_id = prev.company_id
    AND curr.fiscal_quarter = prev.fiscal_quarter
    AND curr.fiscal_year = prev.fiscal_year + 1
WHERE curr.company_id = 1
ORDER BY curr.fiscal_year, curr.fiscal_quarter;

-- 8. Revenue Mix % by Segment (each year)
SELECT
    fp.fiscal_year,
    sr.segment_name,
    ROUND(SUM(sr.revenue) / 1e6, 1) AS revenue_m,
    ROUND(SUM(sr.revenue) * 100.0 / SUM(SUM(sr.revenue)) OVER (PARTITION BY fp.fiscal_year), 1) AS mix_pct
FROM segment_revenue sr
JOIN fiscal_periods fp ON sr.period_id = fp.period_id
WHERE sr.company_id = 1
GROUP BY fp.fiscal_year, sr.segment_name
ORDER BY fp.fiscal_year, mix_pct DESC;

-- 9. All Enhanced Metrics Summary (Latest Quarter)
SELECT
    'Capex % of Revenue' AS metric,
    ROUND(ABS(cf.capital_expenditures) / is_.revenue * 100, 1) AS value
FROM cash_flow cf
JOIN income_statement is_ ON cf.period_id = is_.period_id
WHERE cf.company_id = 1
ORDER BY cf.period_id DESC LIMIT 1
UNION ALL
SELECT 'Asset Turnover', ROUND(is_.revenue / bs.total_assets, 2)
FROM income_statement is_
JOIN balance_sheet bs ON is_.period_id = bs.period_id
WHERE is_.company_id = 1 ORDER BY is_.period_id DESC LIMIT 1
UNION ALL
SELECT 'DSO (Days)', ROUND(365 / (is_.revenue / bs.accounts_receivable), 0)
FROM income_statement is_
JOIN balance_sheet bs ON is_.period_id = bs.period_id
WHERE is_.company_id = 1 ORDER BY is_.period_id DESC LIMIT 1
UNION ALL
SELECT 'DIO (Days)', ROUND(365 / (is_.cost_of_goods_sold / bs.inventory), 0)
FROM income_statement is_
JOIN balance_sheet bs ON is_.period_id = bs.period_id
WHERE is_.company_id = 1 ORDER BY is_.period_id DESC LIMIT 1
UNION ALL
SELECT 'DPO (Days)', ROUND(365 / (is_.cost_of_goods_sold / bs.accounts_payable), 0)
FROM income_statement is_
JOIN balance_sheet bs ON is_.period_id = bs.period_id
WHERE is_.company_id = 1 ORDER BY is_.period_id DESC LIMIT 1
UNION ALL
SELECT 'COGS %', ROUND(is_.cost_of_goods_sold / is_.revenue * 100, 1)
FROM income_statement is_ WHERE is_.company_id = 1 ORDER BY is_.period_id DESC LIMIT 1
UNION ALL
SELECT 'R&D %', ROUND(is_.research_development / is_.revenue * 100, 1)
FROM income_statement is_ WHERE is_.company_id = 1 ORDER BY is_.period_id DESC LIMIT 1
UNION ALL
SELECT 'SG&A %', ROUND((is_.selling_expenses + is_.general_admin_expenses) / is_.revenue * 100, 1)
FROM income_statement is_ WHERE is_.company_id = 1 ORDER BY is_.period_id DESC LIMIT 1;
