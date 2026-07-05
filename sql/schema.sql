-- Financial Performance Analysis - Database Schema
-- Database: financial_analysis

CREATE DATABASE IF NOT EXISTS financial_analysis;
USE financial_analysis;

-- 1. Company Info
CREATE TABLE companies (
    company_id INT PRIMARY KEY AUTO_INCREMENT,
    company_name VARCHAR(100),
    ticker VARCHAR(10),
    sector VARCHAR(50),
    industry VARCHAR(50),
    founded_year INT,
    headquarters VARCHAR(100)
);

-- 2. Fiscal Calendar
CREATE TABLE fiscal_periods (
    period_id INT PRIMARY KEY AUTO_INCREMENT,
    fiscal_year INT,
    fiscal_quarter INT,
    quarter_label VARCHAR(10),
    start_date DATE,
    end_date DATE,
    period_type VARCHAR(20)
);

-- 3. Income Statement
CREATE TABLE income_statement (
    statement_id INT PRIMARY KEY AUTO_INCREMENT,
    company_id INT,
    period_id INT,
    revenue DECIMAL(18,2),
    cost_of_goods_sold DECIMAL(18,2),
    gross_profit DECIMAL(18,2),
    selling_expenses DECIMAL(18,2),
    general_admin_expenses DECIMAL(18,2),
    research_development DECIMAL(18,2),
    total_operating_expenses DECIMAL(18,2),
    operating_income DECIMAL(18,2),
    interest_expense DECIMAL(18,2),
    other_income DECIMAL(18,2),
    income_before_tax DECIMAL(18,2),
    tax_expense DECIMAL(18,2),
    net_income DECIMAL(18,2),
    eps_basic DECIMAL(10,4),
    eps_diluted DECIMAL(10,4),
    weighted_avg_shares BIGINT,
    FOREIGN KEY (company_id) REFERENCES companies(company_id),
    FOREIGN KEY (period_id) REFERENCES fiscal_periods(period_id)
);

-- 4. Balance Sheet
CREATE TABLE balance_sheet (
    statement_id INT PRIMARY KEY AUTO_INCREMENT,
    company_id INT,
    period_id INT,
    cash_and_equivalents DECIMAL(18,2),
    accounts_receivable DECIMAL(18,2),
    inventory DECIMAL(18,2),
    prepaid_expenses DECIMAL(18,2),
    total_current_assets DECIMAL(18,2),
    property_plant_equipment DECIMAL(18,2),
    intangible_assets DECIMAL(18,2),
    goodwill DECIMAL(18,2),
    long_term_investments DECIMAL(18,2),
    total_noncurrent_assets DECIMAL(18,2),
    total_assets DECIMAL(18,2),
    accounts_payable DECIMAL(18,2),
    accrued_expenses DECIMAL(18,2),
    short_term_debt DECIMAL(18,2),
    current_portion_lt_debt DECIMAL(18,2),
    total_current_liabilities DECIMAL(18,2),
    long_term_debt DECIMAL(18,2),
    deferred_tax_liabilities DECIMAL(18,2),
    total_noncurrent_liabilities DECIMAL(18,2),
    total_liabilities DECIMAL(18,2),
    common_stock DECIMAL(18,2),
    retained_earnings DECIMAL(18,2),
    treasury_stock DECIMAL(18,2),
    total_equity DECIMAL(18,2),
    total_liabilities_equity DECIMAL(18,2),
    FOREIGN KEY (company_id) REFERENCES companies(company_id),
    FOREIGN KEY (period_id) REFERENCES fiscal_periods(period_id)
);

-- 5. Cash Flow Statement
CREATE TABLE cash_flow (
    statement_id INT PRIMARY KEY AUTO_INCREMENT,
    company_id INT,
    period_id INT,
    net_income DECIMAL(18,2),
    depreciation_amortization DECIMAL(18,2),
    stock_based_comp DECIMAL(18,2),
    changes_in_ar DECIMAL(18,2),
    changes_in_inventory DECIMAL(18,2),
    changes_in_ap DECIMAL(18,2),
    other_operating_activities DECIMAL(18,2),
    net_cash_operations DECIMAL(18,2),
    capital_expenditures DECIMAL(18,2),
    asset_sales DECIMAL(18,2),
    net_cash_investing DECIMAL(18,2),
    debt_proceeds DECIMAL(18,2),
    debt_repayment DECIMAL(18,2),
    dividends_paid DECIMAL(18,2),
    stock_repurchase DECIMAL(18,2),
    net_cash_financing DECIMAL(18,2),
    net_change_in_cash DECIMAL(18,2),
    beginning_cash DECIMAL(18,2),
    ending_cash DECIMAL(18,2),
    FOREIGN KEY (company_id) REFERENCES companies(company_id),
    FOREIGN KEY (period_id) REFERENCES fiscal_periods(period_id)
);

-- 6. Segment / Product Line Revenue
CREATE TABLE segment_revenue (
    segment_id INT PRIMARY KEY AUTO_INCREMENT,
    company_id INT,
    period_id INT,
    segment_name VARCHAR(50),
    region VARCHAR(50),
    revenue DECIMAL(18,2),
    cost_of_goods_sold DECIMAL(18,2),
    gross_profit DECIMAL(18,2),
    segment_profit DECIMAL(18,2),
    FOREIGN KEY (company_id) REFERENCES companies(company_id),
    FOREIGN KEY (period_id) REFERENCES fiscal_periods(period_id)
);

-- 7. Financial Ratios (pre-calculated)
CREATE TABLE financial_ratios (
    ratio_id INT PRIMARY KEY AUTO_INCREMENT,
    company_id INT,
    period_id INT,
    gross_margin_pct DECIMAL(8,4),
    operating_margin_pct DECIMAL(8,4),
    net_margin_pct DECIMAL(8,4),
    return_on_equity_pct DECIMAL(8,4),
    return_on_assets_pct DECIMAL(8,4),
    current_ratio DECIMAL(8,4),
    quick_ratio DECIMAL(8,4),
    debt_to_equity DECIMAL(8,4),
    interest_coverage DECIMAL(8,4),
    asset_turnover DECIMAL(8,4),
    inventory_turnover DECIMAL(8,4),
    revenue_growth_pct DECIMAL(8,4),
    net_income_growth_pct DECIMAL(8,4),
    eps_growth_pct DECIMAL(8,4),
    FOREIGN KEY (company_id) REFERENCES companies(company_id),
    FOREIGN KEY (period_id) REFERENCES fiscal_periods(period_id)
);
