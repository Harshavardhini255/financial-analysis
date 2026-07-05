# Financial Performance Dashboard - Power BI Setup Guide

## Step 1: Load Data

1. Open Power BI Desktop → **Get Data** → **Text/CSV**
2. Load these files from `financial-analysis/data/`:
   - `income_statement.csv`
   - `balance_sheet.csv`
   - `cash_flow.csv`
   - `segment_revenue.csv`
   - `financial_ratios.csv`
   - `fiscal_periods.csv`
3. Click **Transform Data** → promote headers and ensure correct data types

## Step 2: Create Relationships

| From (FK) | To (PK) |
|-----------|---------|
| income_statement[period_id] | fiscal_periods[period_id] |
| balance_sheet[period_id] | fiscal_periods[period_id] |
| cash_flow[period_id] | fiscal_periods[period_id] |
| segment_revenue[period_id] | fiscal_periods[period_id] |
| financial_ratios[period_id] | fiscal_periods[period_id] |

## Step 3: Key DAX Measures

```dax
// Revenue Measures
Total Revenue = SUM(income_statement[revenue])
Revenue YoY Growth = 
    VAR CurrentYear = SUM(income_statement[revenue])
    VAR PriorYear = CALCULATE(SUM(income_statement[revenue]), 
        FILTER(ALL(fiscal_periods), fiscal_periods[fiscal_year] = MAX(fiscal_periods[fiscal_year]) - 1))
    RETURN DIVIDE(CurrentYear - PriorYear, PriorYear, 0)

// Profitability
Gross Profit = SUM(income_statement[gross_profit])
Gross Margin = DIVIDE([Gross Profit], [Total Revenue], 0)
Operating Income = SUM(income_statement[operating_income])
Operating Margin = DIVIDE([Operating Income], [Total Revenue], 0)
Net Income = SUM(income_statement[net_income])
Net Margin = DIVIDE([Net Income], [Total Revenue], 0)

// Per Share
EPS = SUM(income_statement[eps_diluted])
EPS Growth = 
    VAR Current = [EPS]
    VAR Prior = CALCULATE([EPS], 
        FILTER(ALL(fiscal_periods), fiscal_periods[period_id] = MAX(fiscal_periods[period_id]) - 4))
    RETURN DIVIDE(Current - Prior, Prior, 0)

// Balance Sheet
Total Assets = SUM(balance_sheet[total_assets])
Total Equity = SUM(balance_sheet[total_equity])
Total Liabilities = SUM(balance_sheet[total_liabilities])
Current Ratio = DIVIDE(SUM(balance_sheet[total_current_assets]), SUM(balance_sheet[total_current_liabilities]), 0)
Debt to Equity = DIVIDE(SUM(balance_sheet[total_liabilities]), SUM(balance_sheet[total_equity]), 0)

// Cash Flow
Operating CF = SUM(cash_flow[net_cash_operations])
Free Cash Flow = SUM(cash_flow[net_cash_operations]) + SUM(cash_flow[capital_expenditures])
Capex = SUM(cash_flow[capital_expenditures])

// Ratios (from pre-calculated table)
ROE = AVERAGE(financial_ratios[return_on_equity_pct])
ROA = AVERAGE(financial_ratios[return_on_assets_pct])

// Growth
Revenue CAGR = 
    VAR FirstRev = CALCULATE([Total Revenue], 
        FILTER(ALL(fiscal_periods), fiscal_periods[fiscal_year] = MIN(fiscal_periods[fiscal_year])))
    VAR LastRev = CALCULATE([Total Revenue], 
        FILTER(ALL(fiscal_periods), fiscal_periods[fiscal_year] = MAX(fiscal_periods[fiscal_year])))
    VAR Years = MAX(fiscal_periods[fiscal_year]) - MIN(fiscal_periods[fiscal_year])
    RETURN DIVIDE(LastRev, FirstRev, 0) ^ (1 / Years) - 1
```

## Step 4: Dashboard Pages

### Page 1: Executive Summary
| Visual | Details |
|--------|---------|
| **4 KPI Cards** | Revenue (Current Year), Net Income, EPS, FCF |
| **Line chart** | Revenue & Net Income trend (by quarter) |
| **Gauge** | Gross Margin with target (65%) |
| **Gauge** | ROE with target (20%) |
| **Table** | Annual Summary: Revenue, GP, OI, NI, Growth % |
| **Waterfall** | Revenue breakdown by quarter (current year) |

### Page 2: Profitability Deep-Dive
| Visual | Details |
|--------|---------|
| **Area chart** | Gross Margin, Operating Margin, Net Margin trend |
| **100% stacked bar** | Revenue breakdown: COGS, OPEX, Net Income by year |
| **Clustered bar** | Segment margins comparison |
| **Line chart** | EPS trend |
| **Scatter** | Revenue vs Net Income by quarter |

### Page 3: Balance Sheet & Health
| Visual | Details |
|--------|---------|
| **Stacked area** | Assets vs Liabilities vs Equity |
| **Line chart** | Current Ratio & Quick Ratio |
| **Gauge** | Debt-to-Equity |
| **Bar chart** | Working Capital components |
| **Donut** | Asset composition |

### Page 4: Cash Flow
| Visual | Details |
|--------|---------|
| **Stacked column** | Operating, Investing, Financing CF |
| **Line + bar** | Operating CF vs Net Income (quality check) |
| **Bar chart** | FCF trend with Capex overlay |
| **Ribbon** | Cash conversion cycle |
| **KPI** | FCF Yield |

### Page 5: Segment Analysis
| Visual | Details |
|--------|---------|
| **100% stacked bar** | Revenue by Segment (each year) |
| **Treemap** | Revenue by Region |
| **Line chart** | Segment growth rates |
| **Matrix** | Segment x Region revenue |
| **Bar chart** | Segment profitability |

### Page 6: Growth & Ratios
| Visual | Details |
|--------|---------|
| **Line chart** | Revenue Growth % (YoY) |
| **Line chart** | DuPont ROE decomposition |
| **Scatter** | ROE vs Debt-to-Equity |
| **Table** | All ratios by period |
| **KPI** | CAGR |

## Step 5: Slicers & Filters

- **Fiscal Year** (dropdown/slider)
- **Fiscal Quarter** (dropdown)
- **Segment Name** (dropdown) — for segment page
- **Region** (dropdown)

## Step 6: Publish

1. Click **Publish** → select workspace
2. Set up **scheduled refresh** for CSV files
3. Configure **Q&A visuals** for natural language queries
4. Set up **data alerts** on key metrics (e.g., Margin < 55%)
