import pandas as pd
import numpy as np
import random
import os

np.random.seed(42)
random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
os.makedirs(OUTPUT_DIR, exist_ok=True)

YEARS = list(range(2021, 2026))
QUARTERS = [1, 2, 3, 4]
SEGMENTS = ['Cloud Services', 'Enterprise Software', 'Hardware', 'Consulting']
REGIONS = ['North America', 'Europe', 'Asia Pacific', 'Rest of World']

# ---- Base financial parameters ----
BASE_REVENUE = 1_200_000_000  # $1.2B starting annual revenue
REVENUE_GROWTH = {2021: 0.12, 2022: 0.15, 2023: 0.18, 2024: 0.14, 2025: 0.11}
GROSS_MARGIN = 0.62
OPEX_PCT = 0.38  # operating expenses as % of revenue
TAX_RATE = 0.21
INTEREST_RATE = 0.035
SHARES_OUTSTANDING = 50_000_000

def generate_fiscal_periods():
    records = []
    for year in YEARS:
        for q in QUARTERS:
            start_month = (q - 1) * 3 + 1
            end_month = start_month + 2
            end_day = 30 if end_month in [4, 6, 9, 11] else 31
            if end_month == 3: end_day = 28  # no leap yr
            period_id = (year - 2020) * 4 + q
            records.append({
                'period_id': period_id,
                'fiscal_year': year,
                'fiscal_quarter': q,
                'quarter_label': f"Q{q} {year}",
                'start_date': f"{year}-{start_month:02d}-01",
                'end_date': f"{year}-{end_month:02d}-{end_day:02d}",
                'period_type': 'Quarterly'
            })
    return pd.DataFrame(records)

def quarterly_allocation(year, quarter):
    """Revenue seasonal pattern: Q4 highest, Q1 lowest"""
    seasonal = {1: 0.20, 2: 0.23, 3: 0.25, 4: 0.32}
    base = BASE_REVENUE * (1 + REVENUE_GROWTH[year])
    return base * seasonal[quarter]

def generate_income_statement(periods):
    records = []
    for _, period in periods.iterrows():
        year = period['fiscal_year']
        q = period['fiscal_quarter']
        seasonal_rev = quarterly_allocation(year, q)

        revenue = seasonal_rev * np.random.uniform(0.97, 1.03)
        cogs = revenue * (1 - GROSS_MARGIN) * np.random.uniform(0.98, 1.02)
        gross_profit = revenue - cogs

        rd = revenue * 0.09 * np.random.uniform(0.95, 1.05)
        sg = revenue * 0.14 * np.random.uniform(0.96, 1.04)
        ga = revenue * 0.06 * np.random.uniform(0.97, 1.03)
        total_opex = rd + sg + ga

        operating_income = gross_profit - total_opex

        interest = (BASE_REVENUE * 0.15) * INTEREST_RATE / 4 * np.random.uniform(0.95, 1.05)
        other_income = revenue * 0.005 * np.random.uniform(0.5, 1.5)

        income_before_tax = operating_income - interest + other_income
        tax = income_before_tax * TAX_RATE * np.random.uniform(0.97, 1.03)
        net_income = income_before_tax - tax

        records.append({
            'statement_id': period['period_id'],
            'company_id': 1,
            'period_id': period['period_id'],
            'revenue': round(revenue, 2),
            'cost_of_goods_sold': round(cogs, 2),
            'gross_profit': round(gross_profit, 2),
            'selling_expenses': round(sg * 0.6, 2),
            'general_admin_expenses': round(ga, 2),
            'research_development': round(rd, 2),
            'total_operating_expenses': round(total_opex, 2),
            'operating_income': round(operating_income, 2),
            'interest_expense': round(interest, 2),
            'other_income': round(other_income, 2),
            'income_before_tax': round(income_before_tax, 2),
            'tax_expense': round(tax, 2),
            'net_income': round(net_income, 2),
            'eps_basic': round(net_income / SHARES_OUTSTANDING, 4),
            'eps_diluted': round(net_income / (SHARES_OUTSTANDING * 0.97), 4),
            'weighted_avg_shares': SHARES_OUTSTANDING
        })
    return pd.DataFrame(records)

def generate_balance_sheet(periods, income_stmt):
    records = []
    initial_equity = 800_000_000
    retained = initial_equity

    for idx, (_, period) in enumerate(periods.iterrows()):
        year = period['fiscal_year']
        q = period['fiscal_quarter']
        seasonal_rev = quarterly_allocation(year, q)

        # Assets grow with revenue
        cash = seasonal_rev * 0.15 * np.random.uniform(0.9, 1.1)
        ar = seasonal_rev * 0.12 * np.random.uniform(0.95, 1.05)
        inventory = seasonal_rev * 0.08 * np.random.uniform(0.95, 1.05)
        prepaid = seasonal_rev * 0.02 * np.random.uniform(0.9, 1.1)
        current_assets = cash + ar + inventory + prepaid

        ppe = BASE_REVENUE * 0.4 * (1 + 0.03 * (year - 2020)) * np.random.uniform(0.98, 1.02)
        intangibles = BASE_REVENUE * 0.12 * np.random.uniform(0.98, 1.02)
        goodwill = BASE_REVENUE * 0.08 * np.random.uniform(0.99, 1.01)
        lt_investments = seasonal_rev * 0.05 * np.random.uniform(0.9, 1.1)
        noncurrent_assets = ppe + intangibles + goodwill + lt_investments

        total_assets = current_assets + noncurrent_assets

        # Liabilities
        ap = seasonal_rev * 0.10 * np.random.uniform(0.95, 1.05)
        accrued = seasonal_rev * 0.05 * np.random.uniform(0.95, 1.05)
        std = BASE_REVENUE * 0.05 * np.random.uniform(0.95, 1.05)
        current_lt = BASE_REVENUE * 0.02 * np.random.uniform(0.95, 1.05)
        current_liabilities = ap + accrued + std + current_lt

        ltd = BASE_REVENUE * 0.20 * np.random.uniform(0.97, 1.03)
        deferred_tax = total_assets * 0.01
        noncurrent_liabilities = ltd + deferred_tax

        total_liabilities = current_liabilities + noncurrent_liabilities

        # Equity
        stock = 100_000_000
        ni_row = income_stmt[income_stmt['period_id'] == period['period_id']]
        net_income = ni_row['net_income'].values[0] if len(ni_row) > 0 else 0
        dividends = net_income * 0.25  # 25% payout ratio
        retained += (net_income - dividends)
        treasury = -50_000_000
        total_equity = stock + retained + treasury

        # Balancing
        total_l_eq = total_liabilities + total_equity
        if abs(total_l_eq - total_assets) > 1000:
            retained += (total_assets - total_l_eq)
            total_equity = stock + retained + treasury
            total_l_eq = total_liabilities + total_equity

        records.append({
            'statement_id': period['period_id'],
            'company_id': 1,
            'period_id': period['period_id'],
            'cash_and_equivalents': round(cash, 2),
            'accounts_receivable': round(ar, 2),
            'inventory': round(inventory, 2),
            'prepaid_expenses': round(prepaid, 2),
            'total_current_assets': round(current_assets, 2),
            'property_plant_equipment': round(ppe, 2),
            'intangible_assets': round(intangibles, 2),
            'goodwill': round(goodwill, 2),
            'long_term_investments': round(lt_investments, 2),
            'total_noncurrent_assets': round(noncurrent_assets, 2),
            'total_assets': round(total_assets, 2),
            'accounts_payable': round(ap, 2),
            'accrued_expenses': round(accrued, 2),
            'short_term_debt': round(std, 2),
            'current_portion_lt_debt': round(current_lt, 2),
            'total_current_liabilities': round(current_liabilities, 2),
            'long_term_debt': round(ltd, 2),
            'deferred_tax_liabilities': round(deferred_tax, 2),
            'total_noncurrent_liabilities': round(noncurrent_liabilities, 2),
            'total_liabilities': round(total_liabilities, 2),
            'common_stock': round(stock, 2),
            'retained_earnings': round(retained, 2),
            'treasury_stock': round(treasury, 2),
            'total_equity': round(total_equity, 2),
            'total_liabilities_equity': round(total_l_eq, 2)
        })
    return pd.DataFrame(records)

def generate_cash_flow(periods, income_stmt, balance_sheet):
    records = []
    prev_cash = 100_000_000
    for _, period in periods.iterrows():
        pid = period['period_id']
        ni = income_stmt[income_stmt['period_id'] == pid]['net_income'].values[0]
        dep = np.random.uniform(15_000_000, 25_000_000)
        sbc = np.random.uniform(3_000_000, 8_000_000)

        bs_row = balance_sheet[balance_sheet['period_id'] == pid]
        prev_bs = balance_sheet[balance_sheet['period_id'] == pid - 1]

        if len(prev_bs) > 0:
            chg_ar = -(bs_row['accounts_receivable'].values[0] - prev_bs['accounts_receivable'].values[0])
            chg_inv = -(bs_row['inventory'].values[0] - prev_bs['inventory'].values[0])
            chg_ap = bs_row['accounts_payable'].values[0] - prev_bs['accounts_payable'].values[0]
        else:
            chg_ar = np.random.uniform(-5_000_000, 5_000_000)
            chg_inv = np.random.uniform(-3_000_000, 3_000_000)
            chg_ap = np.random.uniform(2_000_000, 8_000_000)

        other_op = np.random.uniform(-2_000_000, 2_000_000)
        net_op = ni + dep + sbc + chg_ar + chg_inv + chg_ap + other_op

        capex = -np.random.uniform(15_000_000, 30_000_000)
        asset_sales = np.random.uniform(0, 2_000_000)
        net_inv = capex + asset_sales

        debt_proceeds = np.random.uniform(0, 10_000_000) if np.random.random() < 0.3 else 0
        debt_repay = np.random.uniform(-8_000_000, 0) if np.random.random() < 0.3 else 0
        dividends = -ni * 0.25
        buyback = np.random.uniform(-15_000_000, 0) if np.random.random() < 0.4 else 0
        net_fin = debt_proceeds + debt_repay + dividends + buyback

        net_change = net_op + net_inv + net_fin
        end_cash = prev_cash + net_change
        end_cash = max(end_cash, 20_000_000)
        net_change = end_cash - prev_cash

        records.append({
            'statement_id': pid,
            'company_id': 1,
            'period_id': pid,
            'net_income': round(ni, 2),
            'depreciation_amortization': round(dep, 2),
            'stock_based_comp': round(sbc, 2),
            'changes_in_ar': round(chg_ar, 2),
            'changes_in_inventory': round(chg_inv, 2),
            'changes_in_ap': round(chg_ap, 2),
            'other_operating_activities': round(other_op, 2),
            'net_cash_operations': round(net_op, 2),
            'capital_expenditures': round(capex, 2),
            'asset_sales': round(asset_sales, 2),
            'net_cash_investing': round(net_inv, 2),
            'debt_proceeds': round(debt_proceeds, 2),
            'debt_repayment': round(debt_repay, 2),
            'dividends_paid': round(dividends, 2),
            'stock_repurchase': round(buyback, 2),
            'net_cash_financing': round(net_fin, 2),
            'net_change_in_cash': round(net_change, 2),
            'beginning_cash': round(prev_cash, 2),
            'ending_cash': round(end_cash, 2)
        })
        prev_cash = end_cash
    return pd.DataFrame(records)

def generate_segment_revenue(periods):
    records = []
    segment_weights = {'Cloud Services': 0.35, 'Enterprise Software': 0.30, 'Hardware': 0.20, 'Consulting': 0.15}
    region_weights = {'North America': 0.45, 'Europe': 0.25, 'Asia Pacific': 0.20, 'Rest of World': 0.10}

    for _, period in periods.iterrows():
        for seg in SEGMENTS:
            for reg in REGIONS:
                base = quarterly_allocation(period['fiscal_year'], period['fiscal_quarter'])
                rev = base * segment_weights[seg] * region_weights[reg] * np.random.uniform(0.93, 1.07)
                cogs = rev * (1 - GROSS_MARGIN - np.random.uniform(-0.03, 0.03))
                gp = rev - cogs
                sp = gp - rev * np.random.uniform(0.10, 0.18)
                records.append({
                    'segment_id': len(records) + 1,
                    'company_id': 1,
                    'period_id': period['period_id'],
                    'segment_name': seg,
                    'region': reg,
                    'revenue': round(rev, 2),
                    'cost_of_goods_sold': round(cogs, 2),
                    'gross_profit': round(gp, 2),
                    'segment_profit': round(sp, 2)
                })
    return pd.DataFrame(records)

def calculate_financial_ratios(periods, is_df, bs_df):
    records = []
    for _, period in periods.iterrows():
        pid = period['period_id']
        is_row = is_df[is_df['period_id'] == pid]
        bs_row = bs_df[bs_df['period_id'] == pid]
        prev_is = is_df[is_df['period_id'] == pid - 1]
        prev_bs = bs_df[bs_df['period_id'] == pid - 1]

        if is_row.empty or bs_row.empty:
            continue

        r = is_row.iloc[0]['revenue']
        cogs = is_row.iloc[0]['cost_of_goods_sold']
        gp = is_row.iloc[0]['gross_profit']
        oi = is_row.iloc[0]['operating_income']
        ni = is_row.iloc[0]['net_income']
        ie = is_row.iloc[0]['interest_expense']
        ta = bs_row.iloc[0]['total_assets']
        te = bs_row.iloc[0]['total_equity']
        ca = bs_row.iloc[0]['total_current_assets']
        cl = bs_row.iloc[0]['total_current_liabilities']
        cash = bs_row.iloc[0]['cash_and_equivalents']
        ar = bs_row.iloc[0]['accounts_receivable']
        inv = bs_row.iloc[0]['inventory']
        ltd = bs_row.iloc[0]['long_term_debt']
        tl = bs_row.iloc[0]['total_liabilities']
        ppe = bs_row.iloc[0]['property_plant_equipment']

        prev_r = prev_is.iloc[0]['revenue'] if not prev_is.empty else r
        prev_ni = prev_is.iloc[0]['net_income'] if not prev_is.empty else ni
        prev_te = prev_bs.iloc[0]['total_equity'] if not prev_bs.empty else te
        prev_ta = prev_bs.iloc[0]['total_assets'] if not prev_bs.empty else ta

        avg_te = (te + prev_te) / 2
        avg_ta = (ta + prev_ta) / 2

        gm = gp / r * 100 if r > 0 else 0
        om = oi / r * 100 if r > 0 else 0
        nm = ni / r * 100 if r > 0 else 0
        roe = ni / avg_te * 100 if avg_te > 0 else 0
        roa = ni / avg_ta * 100 if avg_ta > 0 else 0
        cr = ca / cl if cl > 0 else 0
        qr = (cash + ar) / cl if cl > 0 else 0
        d_e = tl / te if te > 0 else 0
        ic = oi / abs(ie) if ie != 0 else 0
        at = r / avg_ta if avg_ta > 0 else 0
        it = cogs / inv if inv > 0 else 0
        rev_g = (r - prev_r) / prev_r * 100 if prev_r > 0 else 0
        ni_g = (ni - prev_ni) / abs(prev_ni) * 100 if prev_ni != 0 else 0

        eps = ni / SHARES_OUTSTANDING
        prev_is_2 = is_df[is_df['period_id'] == pid - 4]
        prev_eps = prev_is_2.iloc[0]['net_income'] / SHARES_OUTSTANDING if not prev_is_2.empty else eps
        eps_g = (eps - prev_eps) / abs(prev_eps) * 100 if prev_eps != 0 else 0

        records.append({
            'ratio_id': pid,
            'company_id': 1,
            'period_id': pid,
            'gross_margin_pct': round(gm, 4),
            'operating_margin_pct': round(om, 4),
            'net_margin_pct': round(nm, 4),
            'return_on_equity_pct': round(roe, 4),
            'return_on_assets_pct': round(roa, 4),
            'current_ratio': round(cr, 4),
            'quick_ratio': round(qr, 4),
            'debt_to_equity': round(d_e, 4),
            'interest_coverage': round(ic, 4),
            'asset_turnover': round(at, 4),
            'inventory_turnover': round(it, 4),
            'revenue_growth_pct': round(rev_g, 4),
            'net_income_growth_pct': round(ni_g, 4),
            'eps_growth_pct': round(eps_g, 4)
        })
    return pd.DataFrame(records)

def create_excel(periods, is_df, bs_df, cf_df, seg_df, ratios_df):
    filepath = os.path.join(OUTPUT_DIR, 'financial_analysis.xlsx')
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        periods.to_excel(writer, sheet_name='Fiscal_Periods', index=False)
        is_df.to_excel(writer, sheet_name='Income_Statement', index=False)
        bs_df.to_excel(writer, sheet_name='Balance_Sheet', index=False)
        cf_df.to_excel(writer, sheet_name='Cash_Flow', index=False)
        seg_df.to_excel(writer, sheet_name='Segment_Revenue', index=False)
        ratios_df.to_excel(writer, sheet_name='Financial_Ratios', index=False)

        # Summary Pivot
        summary = is_df.merge(periods, on='period_id')
        pivot = summary.groupby('fiscal_year').agg(
            Revenue=('revenue', 'sum'),
            Gross_Profit=('gross_profit', 'sum'),
            Operating_Income=('operating_income', 'sum'),
            Net_Income=('net_income', 'sum')
        ).round(2)
        pivot.to_excel(writer, sheet_name='Annual_Summary')

        # Ratio Summary
        ratio_summ = ratios_df.merge(periods, on='period_id')
        rp = ratio_summ.groupby('fiscal_year').agg(
            Gross_Margin=('gross_margin_pct', 'mean'),
            Operating_Margin=('operating_margin_pct', 'mean'),
            Net_Margin=('net_margin_pct', 'mean'),
            ROE=('return_on_equity_pct', 'mean'),
            ROA=('return_on_assets_pct', 'mean'),
            Current_Ratio=('current_ratio', 'mean'),
            Debt_to_Equity=('debt_to_equity', 'mean'),
            Rev_Growth=('revenue_growth_pct', 'mean')
        ).round(2)
        rp.to_excel(writer, sheet_name='Ratio_Summary')

        # Segment by Year
        seg_yearly = seg_df.merge(periods, on='period_id')
        seg_pivot = seg_yearly.groupby(['fiscal_year', 'segment_name']).agg(
            Revenue=('revenue', 'sum')
        ).round(2).unstack()
        seg_pivot.to_excel(writer, sheet_name='Segment_Trend')

    print(f"Excel saved: {filepath}")
    return filepath

def main():
    print("Generating Financial Data...")
    periods = generate_fiscal_periods()
    print(f"Periods: {len(periods)}")

    is_df = generate_income_statement(periods)
    print(f"Income Statement: {len(is_df)}")

    bs_df = generate_balance_sheet(periods, is_df)
    print(f"Balance Sheet: {len(bs_df)}")

    cf_df = generate_cash_flow(periods, is_df, bs_df)
    print(f"Cash Flow: {len(cf_df)}")

    seg_df = generate_segment_revenue(periods)
    print(f"Segment Revenue: {len(seg_df)}")

    ratios_df = calculate_financial_ratios(periods, is_df, bs_df)
    print(f"Ratios: {len(ratios_df)}")

    periods.to_csv(os.path.join(OUTPUT_DIR, 'fiscal_periods.csv'), index=False)
    is_df.to_csv(os.path.join(OUTPUT_DIR, 'income_statement.csv'), index=False)
    bs_df.to_csv(os.path.join(OUTPUT_DIR, 'balance_sheet.csv'), index=False)
    cf_df.to_csv(os.path.join(OUTPUT_DIR, 'cash_flow.csv'), index=False)
    seg_df.to_csv(os.path.join(OUTPUT_DIR, 'segment_revenue.csv'), index=False)
    ratios_df.to_csv(os.path.join(OUTPUT_DIR, 'financial_ratios.csv'), index=False)
    print("CSVs saved.")

    create_excel(periods, is_df, bs_df, cf_df, seg_df, ratios_df)
    print("Done!")

if __name__ == '__main__':
    main()
