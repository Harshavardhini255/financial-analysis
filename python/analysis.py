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
    ratios_df = pd.read_csv(os.path.join(DATA_DIR, 'financial_ratios.csv'))
    periods = pd.read_csv(os.path.join(DATA_DIR, 'fiscal_periods.csv'))
    return is_df, bs_df, cf_df, seg_df, ratios_df, periods

def add_period_info(df, periods, cols=None):
    merged = df.merge(periods, on='period_id', how='left')
    if cols:
        return merged[cols]
    return merged

def analyze_income_statement(is_df, periods):
    print("=" * 60)
    print("INCOME STATEMENT ANALYSIS")
    print("=" * 60)
    data = add_period_info(is_df, periods,
        ['fiscal_year', 'fiscal_quarter', 'revenue', 'gross_profit',
         'operating_income', 'net_income', 'eps_diluted'])
    yearly = data.groupby('fiscal_year').agg(
        Revenue=('revenue', 'sum'),
        Gross_Profit=('gross_profit', 'sum'),
        Operating_Income=('operating_income', 'sum'),
        Net_Income=('net_income', 'sum')
    ).round(2)
    print("\nAnnual Performance:")
    print(yearly.to_string())

    yearly['Revenue_Growth'] = yearly['Revenue'].pct_change() * 100
    yearly['Net_Income_Growth'] = yearly['Net_Income'].pct_change() * 100
    print("\nGrowth Rates:")
    print(yearly[['Revenue_Growth', 'Net_Income_Growth']].round(2).to_string())

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    data['quarter_label'] = data['fiscal_year'].astype(str) + '-Q' + data['fiscal_quarter'].astype(str)
    axes[0].plot(data['quarter_label'], data['revenue'] / 1e6, marker='o', color='#2E86AB', linewidth=2)
    axes[0].tick_params(axis='x', rotation=45)
    axes[0].set_title('Revenue Trend ($M)')
    axes[0].set_ylabel('Revenue ($M)')

    axes[1].bar(yearly.index, yearly['Net_Income'] / 1e6, color='#A23B72', width=0.6)
    axes[1].set_title('Annual Net Income ($M)')
    axes[1].set_ylabel('Net Income ($M)')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'revenue_income_trend.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: revenue_income_trend.png")

def analyze_profitability(is_df, periods):
    print("\n" + "=" * 60)
    print("PROFITABILITY ANALYSIS")
    print("=" * 60)
    data = add_period_info(is_df, periods,
        ['fiscal_year', 'fiscal_quarter', 'revenue', 'gross_profit',
         'operating_income', 'net_income'])
    data['Gross_Margin'] = data['gross_profit'] / data['revenue'] * 100
    data['Operating_Margin'] = data['operating_income'] / data['revenue'] * 100
    data['Net_Margin'] = data['net_income'] / data['revenue'] * 100
    yearly = data.groupby('fiscal_year')[['Gross_Margin', 'Operating_Margin', 'Net_Margin']].mean()
    print("\nAverage Margins by Year:")
    print(yearly.round(2).to_string())

    fig, ax = plt.subplots(figsize=(12, 6))
    data['label'] = data['fiscal_year'].astype(str) + '-Q' + data['fiscal_quarter'].astype(str)
    ax.plot(data['label'], data['Gross_Margin'], marker='s', label='Gross Margin', color='#2E86AB')
    ax.plot(data['label'], data['Operating_Margin'], marker='d', label='Operating Margin', color='#A23B72')
    ax.plot(data['label'], data['Net_Margin'], marker='o', label='Net Margin', color='#F18F01')
    ax.tick_params(axis='x', rotation=45)
    ax.set_title('Profitability Margins Trend')
    ax.set_ylabel('Margin %')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'profitability_margins.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: profitability_margins.png")

    fig, ax = plt.subplots(figsize=(10, 6))
    components = ['Gross Profit', 'Operating Expenses', 'Net Income']
    last = data[data['fiscal_year'] == data['fiscal_year'].max()].iloc[-1]
    values = [last['gross_profit'], last['gross_profit'] - last['operating_income'], last['net_income']]
    waterfall_colors = ['#2E86AB', '#E74C3C', '#27AE60']
    bar_width = 0.5
    cumulative = 0
    for i, (comp, val, color) in enumerate(zip(components, values, waterfall_colors)):
        bottom = cumulative if val < 0 else cumulative + min(0, val)
        ax.bar(comp, val, bottom=cumulative if val >= 0 else cumulative + val,
               width=bar_width, color=color, edgecolor='white', linewidth=1.5)
        cumulative += val
        ax.text(i, cumulative, f'${cumulative/1e6:.1f}M', ha='center', va='bottom' if val >= 0 else 'top', fontweight='bold')
    ax.set_title(f"Profit Waterfall ({last['fiscal_year']} Q{last['fiscal_quarter']})")
    ax.axhline(y=0, color='black', linewidth=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'profit_waterfall.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: profit_waterfall.png")

def analyze_balance_sheet(bs_df, periods):
    print("\n" + "=" * 60)
    print("BALANCE SHEET ANALYSIS")
    print("=" * 60)
    data = add_period_info(bs_df, periods,
        ['fiscal_year', 'fiscal_quarter', 'total_assets', 'total_liabilities',
         'total_equity', 'cash_and_equivalents', 'total_current_assets',
         'total_current_liabilities', 'long_term_debt'])
    data['Current_Ratio'] = data['total_current_assets'] / data['total_current_liabilities']
    data['D_E'] = data['total_liabilities'] / data['total_equity']

    yearly = data.groupby('fiscal_year').agg(
        Total_Assets=('total_assets', 'mean'),
        Total_Liabilities=('total_liabilities', 'mean'),
        Total_Equity=('total_equity', 'mean'),
        Current_Ratio=('Current_Ratio', 'mean'),
        D_E=('D_E', 'mean')
    ).round(2)
    print("\nAnnual Balance Sheet Averages:")
    print(yearly.to_string())

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    data['label'] = data['fiscal_year'].astype(str) + '-Q' + data['fiscal_quarter'].astype(str)
    axes[0].plot(data['label'], data['total_assets'] / 1e6, marker='o', label='Assets', color='#2E86AB')
    axes[0].plot(data['label'], data['total_liabilities'] / 1e6, marker='s', label='Liabilities', color='#E74C3C')
    axes[0].plot(data['label'], data['total_equity'] / 1e6, marker='d', label='Equity', color='#27AE60')
    axes[0].tick_params(axis='x', rotation=45)
    axes[0].set_title('Balance Sheet Trend ($M)')
    axes[0].set_ylabel('Amount ($M)')
    axes[0].legend()

    ax2 = axes[1]
    ax2.plot(data['label'], data['Current_Ratio'], marker='o', color='#F18F01', linewidth=2, label='Current Ratio')
    ax2.axhline(y=2.0, color='green', linestyle='--', alpha=0.5, label='Healthy (2.0)')
    ax2.axhline(y=1.0, color='red', linestyle='--', alpha=0.5, label='Risky (1.0)')
    ax2.tick_params(axis='x', rotation=45)
    ax2.set_title('Liquidity: Current Ratio')
    ax2.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'balance_sheet_trend.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: balance_sheet_trend.png")

def analyze_cash_flow(cf_df, periods):
    print("\n" + "=" * 60)
    print("CASH FLOW ANALYSIS")
    print("=" * 60)
    data = add_period_info(cf_df, periods,
        ['fiscal_year', 'fiscal_quarter', 'net_cash_operations',
         'net_cash_investing', 'net_cash_financing', 'capital_expenditures',
         'net_income'])
    yearly = data.groupby('fiscal_year').agg(
        Operating_CF=('net_cash_operations', 'sum'),
        Investing_CF=('net_cash_investing', 'sum'),
        Financing_CF=('net_cash_financing', 'sum'),
        Capex=('capital_expenditures', 'sum'),
        Net_Income=('net_income', 'sum')
    ).round(2)
    yearly['FCF'] = yearly['Operating_CF'] + yearly['Capex']
    yearly['FCF_Margin'] = yearly['FCF'] / yearly['Net_Income'] * 100
    print("\nAnnual Cash Flow:")
    print(yearly.to_string())

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    data['label'] = data['fiscal_year'].astype(str) + '-Q' + data['fiscal_quarter'].astype(str)
    axes[0].plot(data['label'], data['net_cash_operations'] / 1e6, marker='o', label='Operating', color='#2E86AB')
    axes[0].plot(data['label'], data['net_cash_investing'] / 1e6, marker='s', label='Investing', color='#E74C3C')
    axes[0].plot(data['label'], data['net_cash_financing'] / 1e6, marker='d', label='Financing', color='#F18F01')
    axes[0].axhline(y=0, color='gray', linewidth=0.5)
    axes[0].tick_params(axis='x', rotation=45)
    axes[0].set_title('Cash Flow Components ($M)')
    axes[0].set_ylabel('Cash Flow ($M)')
    axes[0].legend()

    axes[1].bar(yearly.index, yearly['Operating_CF'] / 1e6, label='Operating CF', color='#2E86AB', alpha=0.8)
    axes[1].bar(yearly.index, yearly['FCF'] / 1e6, label='Free Cash Flow', color='#27AE60', alpha=0.8)
    axes[1].set_title('Operating CF vs Free Cash Flow ($M)')
    axes[1].set_ylabel('Amount ($M)')
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'cash_flow_analysis.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: cash_flow_analysis.png")

def analyze_segments(seg_df, periods):
    print("\n" + "=" * 60)
    print("SEGMENT ANALYSIS")
    print("=" * 60)
    data = add_period_info(seg_df, periods,
        ['fiscal_year', 'segment_name', 'region', 'revenue', 'gross_profit', 'segment_profit'])
    seg_yearly = data.groupby(['fiscal_year', 'segment_name']).agg(Revenue=('revenue', 'sum')).reset_index()
    seg_pivot = seg_yearly.pivot(index='fiscal_year', columns='segment_name', values='Revenue')
    print("\nRevenue by Segment ($):")
    print(seg_pivot.round(2).to_string())

    fig, ax = plt.subplots(figsize=(12, 6))
    seg_pivot_plot = seg_pivot / 1e6
    seg_pivot_plot.plot(kind='bar', ax=ax, width=0.8)
    ax.set_title('Revenue by Segment ($M)')
    ax.set_ylabel('Revenue ($M)')
    ax.set_xlabel('Year')
    ax.legend(title='Segment')
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'segment_revenue.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: segment_revenue.png")

    region_yearly = data.groupby(['fiscal_year', 'region']).agg(Revenue=('revenue', 'sum')).reset_index()
    fig, ax = plt.subplots(figsize=(12, 6))
    for region in data['region'].unique():
        rdata = region_yearly[region_yearly['region'] == region]
        ax.plot(rdata['fiscal_year'], rdata['Revenue'] / 1e6, marker='o', label=region, linewidth=2)
    ax.set_title('Revenue by Region ($M)')
    ax.set_ylabel('Revenue ($M)')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'regional_revenue.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: regional_revenue.png")

def analyze_ratios(ratios_df, periods):
    print("\n" + "=" * 60)
    print("FINANCIAL RATIOS")
    print("=" * 60)
    data = add_period_info(ratios_df, periods,
        ['fiscal_year', 'fiscal_quarter', 'gross_margin_pct', 'operating_margin_pct',
         'net_margin_pct', 'return_on_equity_pct', 'return_on_assets_pct',
         'current_ratio', 'debt_to_equity', 'revenue_growth_pct', 'net_income_growth_pct'])
    data['label'] = data['fiscal_year'].astype(str) + '-Q' + data['fiscal_quarter'].astype(str)

    print("\nKey Ratios (Latest Quarter):")
    latest = data[data['fiscal_year'] == data['fiscal_year'].max()]
    latest = latest[latest['fiscal_quarter'] == latest['fiscal_quarter'].max()]
    print(latest.round(2).to_string())

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes[0, 0].plot(data['label'], data['gross_margin_pct'], marker='o', color='#2E86AB', linewidth=2)
    axes[0, 0].set_title('Gross Margin %')
    axes[0, 0].tick_params(axis='x', rotation=45)

    axes[0, 1].plot(data['label'], data['return_on_equity_pct'], marker='s', color='#A23B72', linewidth=2)
    axes[0, 1].set_title('Return on Equity %')
    axes[0, 1].tick_params(axis='x', rotation=45)

    axes[1, 0].plot(data['label'], data['current_ratio'], marker='d', color='#F18F01', linewidth=2)
    axes[1, 0].axhline(y=2, color='green', linestyle='--', alpha=0.5)
    axes[1, 0].set_title('Current Ratio')
    axes[1, 0].tick_params(axis='x', rotation=45)

    axes[1, 1].plot(data['label'], data['debt_to_equity'], marker='^', color='#E74C3C', linewidth=2)
    axes[1, 1].set_title('Debt-to-Equity')
    axes[1, 1].tick_params(axis='x', rotation=45)

    plt.suptitle('Key Financial Ratios Trend', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'financial_ratios.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: financial_ratios.png")

def main():
    is_df, bs_df, cf_df, seg_df, ratios_df, periods = load_data()

    analyze_income_statement(is_df, periods)
    analyze_profitability(is_df, periods)
    analyze_balance_sheet(bs_df, periods)
    analyze_cash_flow(cf_df, periods)
    analyze_segments(seg_df, periods)
    analyze_ratios(ratios_df, periods)

    print("\n" + "=" * 60)
    print("KEY FINANCIAL INSIGHTS")
    print("=" * 60)
    data = add_period_info(is_df, periods, ['fiscal_year', 'revenue', 'net_income'])
    yearly = data.groupby('fiscal_year').sum()
    print(f"1. Revenue growth (2021-2025): {yearly['revenue'].iloc[0]/1e6:.0f}M -> {yearly['revenue'].iloc[-1]/1e6:.0f}M")
    print(f"2. CAGR: {((yearly['revenue'].iloc[-1]/yearly['revenue'].iloc[0])**(1/4)-1)*100:.1f}%")
    print(f"3. Net income growth: {yearly['net_income'].iloc[0]/1e6:.0f}M -> {yearly['net_income'].iloc[-1]/1e6:.0f}M")
    ratios_data = add_period_info(ratios_df, periods, ['fiscal_year', 'gross_margin_pct', 'net_margin_pct', 'return_on_equity_pct', 'current_ratio'])
    latest = ratios_data[ratios_data['fiscal_year'] == ratios_data['fiscal_year'].max()].iloc[-1]
    print(f"4. Latest Gross Margin: {latest['gross_margin_pct']:.1f}%")
    print(f"5. Latest Net Margin: {latest['net_margin_pct']:.1f}%")
    print(f"6. Latest ROE: {latest['return_on_equity_pct']:.1f}%")
    print(f"7. Latest Current Ratio: {latest['current_ratio']:.2f}")
    print(f"\nCharts saved to: {OUTPUT_DIR}/")

if __name__ == '__main__':
    main()
