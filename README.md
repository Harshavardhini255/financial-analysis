# Financial Performance Analysis Dashboard

A comprehensive financial analysis solution using **SQL**, **Python**, **Excel**, and **Power BI** to analyze income statements, balance sheets, cash flow, profitability, and growth metrics.

## Project Structure

```
financial-analysis/
├── data/                    # CSV and Excel data files
│   ├── income_statement.csv
│   ├── balance_sheet.csv
│   ├── cash_flow.csv
│   ├── segment_revenue.csv
│   ├── financial_ratios.csv
│   ├── fiscal_periods.csv
│   └── financial_analysis.xlsx
├── sql/                     # Database schema and queries
│   ├── schema.sql           # 7 tables (IS, BS, CF, segments, ratios)
│   └── queries.sql          # 12 analytical queries + DuPont analysis
├── python/                  # Data generation and analysis scripts
│   ├── generate_data.py     # Generates 5 years of quarterly financials
│   ├── analysis.py          # Financial ratio & trend analysis + charts
│   └── requirements.txt
├── powerbi/
│   └── FINANCE_DASHBOARD_GUIDE.md
├── output/                  # Generated charts (8 PNGs)
├── streamlit_app.py         # Live interactive dashboard
├── requirements.txt         # Streamlit Cloud dependencies
└── README.md
```

## Quick Start

### 1. Generate Data
```bash
cd python
pip install -r requirements.txt
python generate_data.py
```
Creates 6 CSVs + Excel workbook with 5 years of quarterly financial data.

### 2. Run Analysis
```bash
python analysis.py
```
Generates 8 charts and prints key financial insights.

### 3. View Live Dashboard
```bash
streamlit run streamlit_app.py
```
Or deploy to Streamlit Cloud (streamlit.io/cloud).

### 4. SQL Analysis
Run `sql/schema.sql` then `sql/queries.sql` for 12 analytical queries.

### 5. Power BI
Follow `powerbi/FINANCE_DASHBOARD_GUIDE.md` for DAX measures and 6 dashboard pages.

## Financial Metrics Tracked

| Category | Metrics |
|----------|---------|
| **Revenue** | Revenue, Growth %, CAGR, EPS |
| **Profitability** | Gross Margin, Operating Margin, Net Margin |
| **Returns** | ROE, ROA, DuPont Decomposition |
| **Liquidity** | Current Ratio, Quick Ratio |
| **Solvency** | Debt-to-Equity, Interest Coverage |
| **Cash Flow** | Operating CF, Free Cash Flow, FCF Margin |
| **Segments** | Product Lines, Regional Revenue |
| **Efficiency** | Asset Turnover, Inventory Turnover |
