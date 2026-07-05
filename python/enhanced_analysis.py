import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (14, 6)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_data():
    is_df = pd.read_csv(os.path.join(DATA_DIR, 'income_statement.csv'))
    bs_df = pd.read_csv(os.path.join(DATA_DIR, 'balance_sheet.csv'))
    cf_df = pd.read_csv(os.path.join(DATA_DIR, 'cash_flow.csv'))
    seg_df = pd.read_csv(os.path.join(DATA_DIR, 'segment_revenue.csv'))
    periods = pd.read_csv(os.path.join(DATA_DIR, 'fiscal_periods.csv'))
    for df in [is_df, bs_df, cf_df, seg_df]:
        df['fiscal_year'] = df['period_id'].map(
            periods.set_index('period_id')['fiscal_year'])
        df['fiscal_quarter'] = df['period_id'].map(
            periods.set_index('period_id')['fiscal_quarter'])
        df['quarter_label'] = df['fiscal_year'].astype(str) + '-Q' + df['fiscal_quarter'].astype(str)
    return is_df, bs_df, cf_df, seg_df, periods

is_df, bs_df, cf_df, seg_df, periods = load_data()

def expense_trend_analysis(is_df):
    print("=" * 70)
    print("EXPENSE TREND ANALYSIS")
    print("=" * 70)
    is_df['COGS_pct'] = is_df['cost_of_goods_sold'] / is_df['revenue'] * 100
    is_df['R&D_pct'] = is_df['research_development'] / is_df['revenue'] * 100
    is_df['SG&A_pct'] = (is_df['selling_expenses'] + is_df['general_admin_expenses']) / is_df['revenue'] * 100
    is_df['Total_OpEx_pct'] = is_df['total_operating_expenses'] / is_df['revenue'] * 100

    yearly = is_df.groupby('fiscal_year').agg(
        Revenue=('revenue', 'sum'),
        COGS=('cost_of_goods_sold', 'sum'),
        RD=('research_development', 'sum'),
        SG=('selling_expenses', 'sum'),
        GA=('general_admin_expenses', 'sum'),
    ).reset_index()
    yearly['COGS_pct'] = yearly['COGS'] / yearly['Revenue'] * 100
    yearly['RD_pct'] = yearly['RD'] / yearly['Revenue'] * 100
    yearly['SGA_pct'] = (yearly['SG'] + yearly['GA']) / yearly['Revenue'] * 100
    print("\nAnnual Expense Ratios (% of Revenue):")
    print(yearly[['fiscal_year', 'COGS_pct', 'RD_pct', 'SGA_pct']].round(2).to_string())

    for col in ['COGS', 'RD', 'SG', 'GA']:
        yearly[f'{col}_Growth'] = yearly[col].pct_change() * 100
    print("\nExpense Growth Rates (% YoY):")
    print(yearly[['fiscal_year', 'COGS_Growth', 'RD_Growth', 'SG_Growth', 'GA_Growth']].round(2).to_string())

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(yearly['fiscal_year'], yearly['COGS_pct'], marker='o', label='COGS %', color='#E74C3C', linewidth=2)
    axes[0].plot(yearly['fiscal_year'], yearly['RD_pct'], marker='s', label='R&D %', color='#3498DB', linewidth=2)
    axes[0].plot(yearly['fiscal_year'], yearly['SGA_pct'], marker='d', label='SG&A %', color='#F39C12', linewidth=2)
    axes[0].set_title('Expense Ratios as % of Revenue')
    axes[0].set_ylabel('% of Revenue')
    axes[0].legend()
    axes[0].set_xticks(yearly['fiscal_year'])

    # Waterfall of expenses for latest year
    latest = is_df[is_df['fiscal_year'] == is_df['fiscal_year'].max()].iloc[-1]
    exp_items = ['Revenue', 'COGS', 'R&D', 'Selling Exp', 'G&A', 'Interest', 'Tax']
    exp_values = [latest['revenue'], -latest['cost_of_goods_sold'], -latest['research_development'],
                  -latest['selling_expenses'], -latest['general_admin_expenses'],
                  -latest['interest_expense'], -latest['tax_expense']]
    cumulative = 0
    colors = ['#2ECC71'] + ['#E74C3C'] * (len(exp_items) - 2) + ['#E74C3C']
    colors[0] = '#3498DB'
    for i, (item, val) in enumerate(zip(exp_items, exp_values)):
        axes[1].bar(item, val, bottom=cumulative if val >= 0 else cumulative + val,
                    width=0.6, color=colors[i], edgecolor='white', linewidth=1.2)
        cumulative += val
        va = 'bottom' if val >= 0 else 'top'
        axes[1].text(i, cumulative, f'${cumulative/1e6:.1f}M',
                     ha='center', va=va, fontweight='bold', fontsize=9)
    axes[1].set_title(f"Revenue-to-Net Income Waterfall ({latest['quarter_label']})")
    axes[1].axhline(y=0, color='black', linewidth=0.5)
    axes[1].tick_params(axis='x', rotation=30)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'expense_analysis.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: expense_analysis.png")

    # Quarterly expense breakdown stacked area
    fig, ax = plt.subplots(figsize=(14, 6))
    is_df_sorted = is_df.sort_values(['fiscal_year', 'fiscal_quarter'])
    x = is_df_sorted['quarter_label']
    ax.fill_between(range(len(x)), 0, is_df_sorted['cost_of_goods_sold'].values / 1e6,
                     label='COGS', alpha=0.7, color='#E74C3C')
    cogs = is_df_sorted['cost_of_goods_sold'].values
    rd = is_df_sorted['research_development'].values
    sg = is_df_sorted['selling_expenses'].values
    ga = is_df_sorted['general_admin_expenses'].values
    interest = is_df_sorted['interest_expense'].values
    tax = is_df_sorted['tax_expense'].values

    ax.fill_between(range(len(x)), cogs/1e6, (cogs+rd)/1e6, label='R&D', alpha=0.7, color='#3498DB')
    ax.fill_between(range(len(x)), (cogs+rd)/1e6, (cogs+rd+sg)/1e6, label='Selling', alpha=0.7, color='#F39C12')
    ax.fill_between(range(len(x)), (cogs+rd+sg)/1e6, (cogs+rd+sg+ga)/1e6, label='G&A', alpha=0.7, color='#9B59B6')
    ax.fill_between(range(len(x)), (cogs+rd+sg+ga)/1e6, (cogs+rd+sg+ga+interest)/1e6, label='Interest', alpha=0.7, color='#1ABC9C')
    ax.fill_between(range(len(x)), (cogs+rd+sg+ga+interest)/1e6, (cogs+rd+sg+ga+interest+tax)/1e6, label='Tax', alpha=0.7, color='#E67E22')
    ax.legend(loc='upper left')
    ax.set_xticks(range(len(x)))
    ax.set_xticklabels(x, rotation=45)
    ax.set_title('Expense Stack - Cost Structure Over Time ($M)')
    ax.set_ylabel('Amount ($M)')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'expense_stacked_area.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: expense_stacked_area.png")

def asset_cost_analysis(bs_df, cf_df, is_df):
    print("\n" + "=" * 70)
    print("ASSET COST & EFFICIENCY ANALYSIS")
    print("=" * 70)
    merged = bs_df.merge(cf_df[['period_id', 'capital_expenditures', 'depreciation_amortization']], on='period_id')
    merged = merged.merge(is_df[['period_id', 'revenue', 'cost_of_goods_sold']], on='period_id')

    merged['Capex_to_Revenue'] = abs(merged['capital_expenditures']) / merged['revenue'] * 100
    merged['Capex_to_Depreciation'] = abs(merged['capital_expenditures']) / merged['depreciation_amortization']
    merged['PP&E_Turnover'] = merged['revenue'] / merged['property_plant_equipment']
    merged['Asset_Turnover'] = merged['revenue'] / merged['total_assets']
    merged['Depreciation_to_PPE'] = merged['depreciation_amortization'] / merged['property_plant_equipment'] * 100

    yearly = merged.groupby('fiscal_year').agg(
        Revenue=('revenue', 'sum'),
        Capex=('capital_expenditures', 'sum'),
        Depreciation=('depreciation_amortization', 'sum'),
        Avg_PPE=('property_plant_equipment', 'mean'),
        Avg_Assets=('total_assets', 'mean')
    ).reset_index()
    yearly['Capex_%_Rev'] = abs(yearly['Capex']) / yearly['Revenue'] * 100
    yearly['Capex/Depr'] = abs(yearly['Capex']) / yearly['Depreciation']
    yearly['PP&E_Turn'] = yearly['Revenue'] / yearly['Avg_PPE']
    yearly['Asset_Turn'] = yearly['Revenue'] / yearly['Avg_Assets']
    print("\nAnnual Asset Efficiency:")
    print(yearly.round(2).to_string())

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes[0, 0].plot(merged['quarter_label'], merged['Capex_to_Revenue'], marker='o', color='#E67E22', linewidth=2)
    axes[0, 0].set_title('Capex as % of Revenue')
    axes[0, 0].tick_params(axis='x', rotation=45)

    axes[0, 1].plot(merged['quarter_label'], merged['Capex_to_Depreciation'], marker='s', color='#3498DB', linewidth=2)
    axes[0, 1].axhline(y=1.0, color='red', linestyle='--', alpha=0.5, label='Maintenance = 1.0')
    axes[0, 1].set_title('Capex / Depreciation Ratio (>1 = growth)')
    axes[0, 1].legend()
    axes[0, 1].tick_params(axis='x', rotation=45)

    axes[1, 0].plot(merged['quarter_label'], merged['PP&E_Turnover'], marker='d', color='#27AE60', linewidth=2)
    axes[1, 0].set_title('PP&E Turnover (Revenue / Net PPE)')
    axes[1, 0].tick_params(axis='x', rotation=45)

    axes[1, 1].plot(merged['quarter_label'], merged['Asset_Turnover'], marker='^', color='#8E44AD', linewidth=2)
    axes[1, 1].set_title('Asset Turnover (Revenue / Total Assets)')
    axes[1, 1].tick_params(axis='x', rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'asset_efficiency.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: asset_efficiency.png")

    # Depreciation vs Capex
    fig, ax = plt.subplots(figsize=(12, 5))
    x = yearly['fiscal_year']
    ax.bar(x - 0.15, abs(yearly['Capex']) / 1e6, width=0.3, label='Capex', color='#E67E22', alpha=0.8)
    ax.bar(x + 0.15, yearly['Depreciation'] / 1e6, width=0.3, label='Depreciation', color='#3498DB', alpha=0.8)
    ax.set_title('Capital Expenditures vs Depreciation ($M)')
    ax.set_ylabel('Amount ($M)')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'capex_vs_depreciation.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: capex_vs_depreciation.png")

def turnover_ratios_analysis(bs_df, is_df):
    print("\n" + "=" * 70)
    print("TURNOVER & WORKING CAPITAL ANALYSIS")
    print("=" * 70)
    merged = bs_df.merge(is_df[['period_id', 'revenue', 'cost_of_goods_sold']], on='period_id')

    # Calculate annual metrics
    merged['AR_Turnover'] = merged['revenue'] / merged['accounts_receivable']
    merged['Inventory_Turnover'] = merged['cost_of_goods_sold'] / merged['inventory']
    merged['AP_Turnover'] = merged['cost_of_goods_sold'] / merged['accounts_payable']
    merged['DSO'] = 365 / merged['AR_Turnover']
    merged['DIO'] = 365 / merged['Inventory_Turnover']
    merged['DPO'] = 365 / merged['AP_Turnover']
    merged['CCC'] = merged['DSO'] + merged['DIO'] - merged['DPO']
    merged['Working_Capital'] = merged['total_current_assets'] - merged['total_current_liabilities']
    merged['WC_Turnover'] = merged['revenue'] / merged['Working_Capital']

    yearly = merged.groupby('fiscal_year').agg(
        AR_Turnover=('AR_Turnover', 'mean'),
        Inv_Turnover=('Inventory_Turnover', 'mean'),
        AP_Turnover=('AP_Turnover', 'mean'),
        DSO=('DSO', 'mean'),
        DIO=('DIO', 'mean'),
        DPO=('DPO', 'mean'),
        CCC=('CCC', 'mean'),
        WC_Turnover=('WC_Turnover', 'mean')
    ).round(2).reset_index()
    print("\nAnnual Turnover & Working Capital Metrics:")
    print(yearly.to_string())

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes[0, 0].plot(merged['quarter_label'], merged['AR_Turnover'], marker='o', color='#3498DB', linewidth=2)
    axes[0, 0].set_title('AR Turnover (Revenue / Receivables)')
    axes[0, 0].tick_params(axis='x', rotation=45)

    axes[0, 1].plot(merged['quarter_label'], merged['Inventory_Turnover'], marker='s', color='#27AE60', linewidth=2)
    axes[0, 1].set_title('Inventory Turnover (COGS / Inventory)')
    axes[0, 1].tick_params(axis='x', rotation=45)

    axes[1, 0].plot(merged['quarter_label'], merged['DSO'], marker='d', color='#E74C3C', linewidth=2, label='DSO')
    axes[1, 0].plot(merged['quarter_label'], merged['DIO'], marker='^', color='#F39C12', linewidth=2, label='DIO')
    axes[1, 0].plot(merged['quarter_label'], merged['DPO'], marker='v', color='#8E44AD', linewidth=2, label='DPO')
    axes[1, 0].set_title('Days Sales Outstanding, Inventory, Payable')
    axes[1, 0].legend()
    axes[1, 0].tick_params(axis='x', rotation=45)

    axes[1, 1].plot(merged['quarter_label'], merged['CCC'], marker='o', color='#E67E22', linewidth=2)
    axes[1, 1].axhline(y=0, color='gray', linestyle='--')
    axes[1, 1].set_title('Cash Conversion Cycle (Days)')
    axes[1, 1].tick_params(axis='x', rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'turnover_ratios.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: turnover_ratios.png")

    # Working Capital trend
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.fill_between(merged['quarter_label'], merged['Working_Capital'] / 1e6, alpha=0.5, color='#3498DB')
    ax.plot(merged['quarter_label'], merged['Working_Capital'] / 1e6, marker='o', color='#2C3E50', linewidth=2)
    ax.set_title('Working Capital Trend ($M)')
    ax.set_ylabel('Working Capital ($M)')
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'working_capital.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: working_capital.png")

def growth_decomposition_analysis(is_df, seg_df):
    print("\n" + "=" * 70)
    print("GROWTH DECOMPOSITION ANALYSIS")
    print("=" * 70)
    yearly = is_df.groupby('fiscal_year').agg(Revenue=('revenue', 'sum'), Net_Income=('net_income', 'sum')).reset_index()

    # TTM (Trailing Twelve Months) growth
    is_df_sorted = is_df.sort_values(['fiscal_year', 'fiscal_quarter'])
    is_df_sorted['TTM_Revenue'] = is_df_sorted['revenue'].rolling(4, min_periods=4).sum()
    is_df_sorted['TTM_NI'] = is_df_sorted['net_income'].rolling(4, min_periods=4).sum()
    is_df_sorted['TTM_Rev_Growth'] = is_df_sorted['TTM_Revenue'].pct_change(4) * 100
    is_df_sorted['TTM_NI_Growth'] = is_df_sorted['TTM_NI'].pct_change(4) * 100
    ttm = is_df_sorted.dropna(subset=['TTM_Rev_Growth'])
    print("\nTrailing Twelve Months Growth (Latest):")
    latest_ttm = ttm.iloc[-1]
    print(f"  TTM Revenue: ${latest_ttm['TTM_Revenue']/1e6:.1f}M")
    print(f"  TTM Rev Growth: {latest_ttm['TTM_Rev_Growth']:.1f}%")
    print(f"  TTM Net Income: ${latest_ttm['TTM_NI']/1e6:.1f}M")
    print(f"  TTM NI Growth: {latest_ttm['TTM_NI_Growth']:.1f}%")

    # Segment CAGR
    seg_yearly = seg_df.groupby(['fiscal_year', 'segment_name'])['revenue'].sum().reset_index()
    print("\nSegment Growth & CAGR (2021-2025):")
    for seg in seg_yearly['segment_name'].unique():
        s = seg_yearly[seg_yearly['segment_name'] == seg].sort_values('fiscal_year')
        start = s[s['fiscal_year'] == s['fiscal_year'].min()]['revenue'].values[0]
        end = s[s['fiscal_year'] == s['fiscal_year'].max()]['revenue'].values[0]
        years = s['fiscal_year'].max() - s['fiscal_year'].min()
        cagr = (end / start) ** (1 / years) - 1
        print(f"  {seg:25s}: ${start/1e6:.0f}M -> ${end/1e6:.0f}M  CAGR: {cagr*100:.1f}%")

    # YoY growth by quarter
    is_df_sorted['YoY_Q_Growth'] = is_df_sorted.groupby('fiscal_quarter')['revenue'].transform(lambda x: x.pct_change() * 100)
    print("\nSame-Quarter YoY Growth (Latest):")
    latest_q_growth = is_df_sorted.dropna(subset=['YoY_Q_Growth']).iloc[-1]
    print(f"  Q{latest_q_growth['fiscal_quarter']} {latest_q_growth['fiscal_year']}: {latest_q_growth['YoY_Q_Growth']:.1f}%")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    ttm_plot = ttm[['quarter_label', 'TTM_Rev_Growth', 'TTM_NI_Growth']]
    axes[0].plot(ttm_plot['quarter_label'], ttm_plot['TTM_Rev_Growth'], marker='o', label='TTM Revenue Growth', color='#3498DB', linewidth=2)
    axes[0].plot(ttm_plot['quarter_label'], ttm_plot['TTM_NI_Growth'], marker='s', label='TTM NI Growth', color='#E74C3C', linewidth=2)
    axes[0].axhline(y=0, color='gray', linestyle='--')
    axes[0].set_title('TTM Growth Rates (%)')
    axes[0].legend()
    axes[0].tick_params(axis='x', rotation=45)

    seg_pivot = seg_yearly.pivot(index='fiscal_year', columns='segment_name', values='revenue')
    seg_pivot_pct = seg_pivot.div(seg_pivot.sum(axis=1), axis=0) * 100
    seg_pivot_pct.plot(kind='bar', ax=axes[1], stacked=True, width=0.7)
    axes[1].set_title('Revenue Mix % by Segment')
    axes[1].set_ylabel('% of Total Revenue')
    axes[1].legend(title='Segment')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'growth_analysis.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: growth_analysis.png")

def main():
    expense_trend_analysis(is_df)
    asset_cost_analysis(bs_df, cf_df, is_df)
    turnover_ratios_analysis(bs_df, is_df)
    growth_decomposition_analysis(is_df, seg_df)

    print("\n" + "=" * 70)
    print("ENHANCED FINANCIAL INSIGHTS SUMMARY")
    print("=" * 70)
    merged = bs_df.merge(cf_df[['period_id', 'depreciation_amortization', 'capital_expenditures']], on='period_id')
    merged_bs = merged.merge(is_df[['period_id', 'revenue', 'cost_of_goods_sold']], on='period_id')
    merged_bs['DSO'] = 365 / (merged_bs['revenue'] / merged_bs['accounts_receivable'])
    merged_bs['DIO'] = 365 / (merged_bs['cost_of_goods_sold'] / merged_bs['inventory'])
    merged_bs['DPO'] = 365 / (merged_bs['cost_of_goods_sold'] / merged_bs['accounts_payable'])
    latest_m = merged_bs[merged_bs['fiscal_year'] == merged_bs['fiscal_year'].max()]
    if len(latest_m) > 0:
        l = latest_m.iloc[-1]
        print(f"1. Capex/Rev: {abs(l['capital_expenditures'])/l['revenue']*100:.1f}%")
        print(f"2. Asset Turnover: {l['revenue']/l['total_assets']:.2f}x")
        print(f"3. DSO: {l['DSO']:.0f} days")
        print(f"4. DIO: {l['DIO']:.0f} days")
        print(f"5. DPO: {l['DPO']:.0f} days")
        print(f"6. Cash Conversion Cycle: {l['DSO']+l['DIO']-l['DPO']:.0f} days")
        print(f"7. WC Turnover: {l['revenue']/(l['total_current_assets']-l['total_current_liabilities']):.2f}x")
    is_df_latest = is_df[is_df['fiscal_year'] == is_df['fiscal_year'].max()]
    if len(is_df_latest) > 0:
        l_is = is_df_latest.iloc[-1]
        print(f"8. COGS %: {l_is['cost_of_goods_sold']/l_is['revenue']*100:.1f}%")
        print(f"9. R&D %: {l_is['research_development']/l_is['revenue']*100:.1f}%")
        print(f"10. SG&A %: {(l_is['selling_expenses']+l_is['general_admin_expenses'])/l_is['revenue']*100:.1f}%")
    print(f"\nCharts saved to: {OUTPUT_DIR}/")

if __name__ == '__main__':
    main()
