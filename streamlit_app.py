import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="Financial Performance Dashboard", layout="wide")

DATA_DIR = "data"

@st.cache_data
def load_data():
    is_df = pd.read_csv(f"{DATA_DIR}/income_statement.csv")
    bs_df = pd.read_csv(f"{DATA_DIR}/balance_sheet.csv")
    cf_df = pd.read_csv(f"{DATA_DIR}/cash_flow.csv")
    seg_df = pd.read_csv(f"{DATA_DIR}/segment_revenue.csv")
    ratios_df = pd.read_csv(f"{DATA_DIR}/financial_ratios.csv")
    periods = pd.read_csv(f"{DATA_DIR}/fiscal_periods.csv")
    return is_df, bs_df, cf_df, seg_df, ratios_df, periods

is_df, bs_df, cf_df, seg_df, ratios_df, periods = load_data()

# Merge period info
is_pd = is_df.merge(periods, on='period_id')
bs_pd = bs_df.merge(periods, on='period_id')
cf_pd = cf_df.merge(periods, on='period_id')
seg_pd = seg_df.merge(periods, on='period_id')
rat_pd = ratios_df.merge(periods, on='period_id')
is_pd['label'] = is_pd['fiscal_year'].astype(str) + '-Q' + is_pd['fiscal_quarter'].astype(str)

# Yearly aggregations
yearly_is = is_pd.groupby('fiscal_year').agg(
    Revenue=('revenue', 'sum'),
    Gross_Profit=('gross_profit', 'sum'),
    Operating_Income=('operating_income', 'sum'),
    Net_Income=('net_income', 'sum'),
    EPS=('eps_diluted', 'mean')
).reset_index()
yearly_is['Revenue_Growth'] = yearly_is['Revenue'].pct_change() * 100
yearly_is['NI_Growth'] = yearly_is['Net_Income'].pct_change() * 100

latest_year = is_pd['fiscal_year'].max()
latest_q = is_pd[is_pd['fiscal_year'] == latest_year]['fiscal_quarter'].max()
latest = is_pd[(is_pd['fiscal_year'] == latest_year) & (is_pd['fiscal_quarter'] == latest_q)].iloc[0]

# ---- Sidebar ----
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/financial-growth.png", width=60)
    st.title("Financial Analysis")
    st.divider()
    years = sorted(is_pd['fiscal_year'].unique())
    sel_years = st.multiselect("Years", years, default=years)
    st.divider()
    segments = sorted(seg_pd['segment_name'].unique())
    sel_segs = st.multiselect("Segments", segments, default=segments)
    st.divider()
    st.metric("CAGR", f"{((yearly_is[yearly_is['fiscal_year']==2025]['Revenue'].values[0] / yearly_is[yearly_is['fiscal_year']==2021]['Revenue'].values[0])**(1/4)-1)*100:.1f}%")
    st.caption(f"Data: FY {min(years)}-{max(years)}")

# KPIs
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
with kpi1:
    rev = yearly_is[yearly_is['fiscal_year'] == latest_year]['Revenue'].values[0]
    prev_rev = yearly_is[yearly_is['fiscal_year'] == latest_year - 1]['Revenue'].values[0] if latest_year > 1 else rev
    rev_g = (rev - prev_rev) / prev_rev * 100
    st.metric(f"Revenue {latest_year}", f"${rev/1e6:.0f}M", f"{rev_g:+.1f}%")
with kpi2:
    ni = yearly_is[yearly_is['fiscal_year'] == latest_year]['Net_Income'].values[0]
    prev_ni = yearly_is[yearly_is['fiscal_year'] == latest_year - 1]['Net_Income'].values[0] if latest_year > 1 else ni
    ni_g = (ni - prev_ni) / prev_ni * 100
    st.metric(f"Net Income {latest_year}", f"${ni/1e6:.0f}M", f"{ni_g:+.1f}%")
with kpi3:
    gm = latest['gross_profit'] / latest['revenue'] * 100
    st.metric(f"Gross Margin (Q{latest_q})", f"{gm:.1f}%")
with kpi4:
    nm = latest['net_income'] / latest['revenue'] * 100
    st.metric(f"Net Margin (Q{latest_q})", f"{nm:.1f}%")
with kpi5:
    eps_v = yearly_is[yearly_is['fiscal_year'] == latest_year]['EPS'].values[0]
    st.metric(f"EPS {latest_year}", f"${eps_v:.2f}")

st.divider()

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    ["P&L Overview", "Profitability", "Expense Analysis", "Balance Sheet",
     "Cash Flow", "Turnover & Efficiency", "Growth & Segments"]
)

# ---- TAB 1: P&L Overview ----
with tab1:
    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=yearly_is['fiscal_year'], y=yearly_is['Revenue']/1e6,
                             name='Revenue', marker_color='#2E86AB'))
        fig.add_trace(go.Bar(x=yearly_is['fiscal_year'], y=yearly_is['Net_Income']/1e6,
                             name='Net Income', marker_color='#27AE60'))
        fig.update_layout(title='Annual Revenue & Net Income ($M)', barmode='group')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=yearly_is['fiscal_year'], y=yearly_is['Revenue_Growth'],
                                 mode='lines+markers', name='Revenue Growth', line=dict(color='#2E86AB', width=3)))
        fig.add_trace(go.Scatter(x=yearly_is['fiscal_year'], y=yearly_is['NI_Growth'],
                                 mode='lines+markers', name='Net Income Growth', line=dict(color='#E74C3C', width=3)))
        fig.update_layout(title='Year-over-Year Growth Rates (%)', yaxis_tickformat='.1f')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        qdata = is_pd[is_pd['fiscal_year'] >= latest_year - 2]
        fig = px.line(qdata, x='label', y='revenue', markers=True,
                      title='Quarterly Revenue Trend',
                      labels={'revenue': 'Revenue ($)', 'label': 'Quarter'})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.line(qdata, x='label', y=['revenue', 'gross_profit', 'operating_income', 'net_income'],
                      markers=True, title='Income Statement Components',
                      labels={'value': 'Amount ($)', 'label': 'Quarter', 'variable': 'Metric'})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Annual Summary")
    display = yearly_is.copy()
    display['Revenue'] = display['Revenue'] / 1e6
    display['Gross_Profit'] = display['Gross_Profit'] / 1e6
    display['Net_Income'] = display['Net_Income'] / 1e6
    st.dataframe(display.round(1), use_container_width=True, hide_index=True,
                 column_config={
                     'Revenue': st.column_config.NumberColumn(format="$%.1fM"),
                     'Gross_Profit': st.column_config.NumberColumn(format="$%.1fM"),
                     'Operating_Income': st.column_config.NumberColumn(format="$%.1fM"),
                     'Net_Income': st.column_config.NumberColumn(format="$%.1fM"),
                     'Revenue_Growth': st.column_config.NumberColumn(format="%.1f%%"),
                     'NI_Growth': st.column_config.NumberColumn(format="%.1f%%"),
                     'EPS': st.column_config.NumberColumn(format="$%.2f"),
                 })

# ---- TAB 2: Profitability ----
with tab2:
    col1, col2 = st.columns(2)
    with col1:
        is_pd['Gross_Margin'] = is_pd['gross_profit'] / is_pd['revenue'] * 100
        is_pd['Operating_Margin'] = is_pd['operating_income'] / is_pd['revenue'] * 100
        is_pd['Net_Margin'] = is_pd['net_income'] / is_pd['revenue'] * 100
        fig = go.Figure()
        for col, color, name in [('Gross_Margin', '#2E86AB', 'Gross Margin'),
                                  ('Operating_Margin', '#F18F01', 'Operating Margin'),
                                  ('Net_Margin', '#27AE60', 'Net Margin')]:
            fig.add_trace(go.Scatter(x=is_pd['label'], y=is_pd[col],
                                     mode='lines+markers', name=name, line=dict(color=color, width=2)))
        fig.update_layout(title='Profitability Margins Trend', yaxis_tickformat='.1f')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        yearly_margins = is_pd.groupby('fiscal_year').agg(
            Gross_Margin=('gross_profit', lambda x: x.sum() / is_pd[is_pd['fiscal_year'].isin(x.index)]['revenue'].sum() * 100)
        ).reset_index()
        yearly_margins_op = is_pd.groupby('fiscal_year').agg(
            Op_Margin=('operating_income', lambda x: x.sum() / is_pd[is_pd['fiscal_year'].isin(x.index)]['revenue'].sum() * 100)
        ).reset_index()
        yearly_margins['Op_Margin'] = yearly_margins_op['Op_Margin']
        fig = go.Figure()
        fig.add_trace(go.Bar(x=yearly_margins['fiscal_year'], y=yearly_margins['Gross_Margin'],
                             name='Gross Margin', marker_color='#2E86AB'))
        fig.add_trace(go.Bar(x=yearly_margins['fiscal_year'], y=yearly_margins['Op_Margin'],
                             name='Operating Margin', marker_color='#F18F01'))
        fig.update_layout(title='Annual Average Margins (%)', barmode='group', yaxis_tickformat='.1f')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        last = is_pd[(is_pd['fiscal_year'] == latest_year) & (is_pd['fiscal_quarter'] == latest_q)].iloc[0]
        fig = go.Figure(go.Waterfall(
            name="Profit",
            orientation="v",
            measure=["relative", "relative", "relative", "total"],
            x=["Revenue", "COGS", "Operating Exp", "Net Income"],
            y=[last['revenue'], -last['cost_of_goods_sold'], 
               -(last['total_operating_expenses']), last['net_income']],
            connector={"line": {"color": "rgb(63, 63, 63)"}},
            decreasing={"marker": {"color": "#E74C3C"}},
            increasing={"marker": {"color": "#27AE60"}},
            totals={"marker": {"color": "#2E86AB"}}
        ))
        fig.update_layout(title=f"Profit Waterfall ({last['fiscal_year']} Q{last['fiscal_quarter']})")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        eps_data = is_pd.groupby('fiscal_year')['eps_diluted'].mean().reset_index()
        fig = px.bar(eps_data, x='fiscal_year', y='eps_diluted',
                     title='Average EPS by Year', color='eps_diluted',
                     color_continuous_scale='Blues',
                     labels={'eps_diluted': 'EPS ($)', 'fiscal_year': 'Year'})
        st.plotly_chart(fig, use_container_width=True)

# ---- TAB 3: Expense Analysis ----
with tab3:
    is_pd['COGS_pct'] = is_pd['cost_of_goods_sold'] / is_pd['revenue'] * 100
    is_pd['RD_pct'] = is_pd['research_development'] / is_pd['revenue'] * 100
    is_pd['SGA_pct'] = (is_pd['selling_expenses'] + is_pd['general_admin_expenses']) / is_pd['revenue'] * 100

    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=is_pd['label'], y=is_pd['COGS_pct'],
                                 mode='lines+markers', name='COGS %', line=dict(color='#E74C3C', width=2)))
        fig.add_trace(go.Scatter(x=is_pd['label'], y=is_pd['RD_pct'],
                                 mode='lines+markers', name='R&D %', line=dict(color='#3498DB', width=2)))
        fig.add_trace(go.Scatter(x=is_pd['label'], y=is_pd['SGA_pct'],
                                 mode='lines+markers', name='SG&A %', line=dict(color='#F39C12', width=2)))
        fig.update_layout(title='Expense Ratios as % of Revenue', yaxis_tickformat='.1f')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        yearly_expense = is_pd.groupby('fiscal_year').agg(
            Revenue=('revenue', 'sum'),
            COGS=('cost_of_goods_sold', 'sum'),
            RD=('research_development', 'sum'),
            SG=('selling_expenses', 'sum'),
            GA=('general_admin_expenses', 'sum'),
        ).reset_index()
        for col in ['COGS', 'RD', 'SG', 'GA']:
            yearly_expense[f'{col}_Growth'] = yearly_expense[col].pct_change() * 100
        fig = go.Figure()
        for col, color, name in [('COGS_Growth', '#E74C3C', 'COGS'), ('RD_Growth', '#3498DB', 'R&D'),
                                  ('SG_Growth', '#F39C12', 'Selling'), ('GA_Growth', '#9B59B6', 'G&A')]:
            fig.add_trace(go.Bar(name=name, x=yearly_expense['fiscal_year'][1:],
                                 y=yearly_expense[col][1:], marker_color=color))
        fig.update_layout(title='Expense Growth Rates (% YoY)', barmode='group')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        is_sorted = is_pd.sort_values(['fiscal_year', 'fiscal_quarter'])
        fig = go.Figure()
        fig.add_trace(go.Scatter(name='COGS', x=is_sorted['label'],
                                 y=is_sorted['cost_of_goods_sold'].values/1e6,
                                 mode='lines', stackgroup='one', line=dict(width=0), fillcolor='#E74C3C'))
        rd_vals = is_sorted['cost_of_goods_sold'].values + is_sorted['research_development'].values
        fig.add_trace(go.Scatter(name='R&D', x=is_sorted['label'], y=rd_vals/1e6,
                                 mode='lines', stackgroup='one', line=dict(width=0), fillcolor='#3498DB'))
        sg_vals = rd_vals + is_sorted['selling_expenses'].values
        fig.add_trace(go.Scatter(name='Selling', x=is_sorted['label'], y=sg_vals/1e6,
                                 mode='lines', stackgroup='one', line=dict(width=0), fillcolor='#F39C12'))
        ga_vals = sg_vals + is_sorted['general_admin_expenses'].values
        fig.add_trace(go.Scatter(name='G&A', x=is_sorted['label'], y=ga_vals/1e6,
                                 mode='lines', stackgroup='one', line=dict(width=0), fillcolor='#9B59B6'))
        interest_vals = ga_vals + is_sorted['interest_expense'].values
        fig.add_trace(go.Scatter(name='Interest', x=is_sorted['label'], y=interest_vals/1e6,
                                 mode='lines', stackgroup='one', line=dict(width=0), fillcolor='#1ABC9C'))
        fig.update_layout(title='Expense Stack ($M) - Cost Structure Over Time')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        last = is_pd[(is_pd['fiscal_year'] == latest_year) & (is_pd['fiscal_quarter'] == latest_q)].iloc[0]
        fig = go.Figure(go.Waterfall(
            name="Expenses", orientation="v",
            measure=["relative", "relative", "relative", "relative", "relative", "total"],
            x=["Revenue", "COGS", "R&D", "SG&A", "Interest & Tax", "Net Income"],
            y=[last['revenue'], -last['cost_of_goods_sold'], -last['research_development'],
               -(last['selling_expenses']+last['general_admin_expenses']),
               -(last['interest_expense']+last['tax_expense']), last['net_income']],
            connector={"line": {"color": "rgb(63,63,63)"}},
            decreasing={"marker": {"color": "#E74C3C"}},
            increasing={"marker": {"color": "#27AE60"}},
            totals={"marker": {"color": "#2E86AB"}}
        ))
        fig.update_layout(title=f"Revenue to Net Income Waterfall ({latest_year} Q{latest_q})")
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(yearly_expense[['fiscal_year', 'COGS', 'RD', 'SG', 'GA', 'COGS_Growth', 'RD_Growth']].round(1),
                 use_container_width=True, hide_index=True,
                 column_config={
                     'COGS': st.column_config.NumberColumn(format="$%.0f"),
                     'RD': st.column_config.NumberColumn(format="$%.0f"),
                     'SG': st.column_config.NumberColumn(format="$%.0f"),
                     'GA': st.column_config.NumberColumn(format="$%.0f"),
                     'COGS_Growth': st.column_config.NumberColumn(format="%.1f%%"),
                     'RD_Growth': st.column_config.NumberColumn(format="%.1f%%"),
                 })

# ---- TAB 4: Balance Sheet ----
with tab4:
    col1, col2 = st.columns(2)
    with col1:
        bs_pd['label'] = bs_pd['fiscal_year'].astype(str) + '-Q' + bs_pd['fiscal_quarter'].astype(str)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=bs_pd['label'], y=bs_pd['total_assets']/1e6,
                                 mode='lines+markers', name='Assets', line=dict(color='#2E86AB', width=2)))
        fig.add_trace(go.Scatter(x=bs_pd['label'], y=bs_pd['total_liabilities']/1e6,
                                 mode='lines+markers', name='Liabilities', line=dict(color='#E74C3C', width=2)))
        fig.add_trace(go.Scatter(x=bs_pd['label'], y=bs_pd['total_equity']/1e6,
                                 mode='lines+markers', name='Equity', line=dict(color='#27AE60', width=2)))
        fig.update_layout(title='Balance Sheet Trend ($M)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        bs_pd['Current_Ratio'] = bs_pd['total_current_assets'] / bs_pd['total_current_liabilities']
        bs_pd['D_E'] = bs_pd['total_liabilities'] / bs_pd['total_equity']
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=bs_pd['label'], y=bs_pd['Current_Ratio'],
                                 mode='lines+markers', name='Current Ratio', line=dict(color='#F18F01', width=2)))
        fig.add_hline(y=2.0, line_dash="dash", line_color="green", annotation_text="Healthy")
        fig.add_hline(y=1.0, line_dash="dash", line_color="red", annotation_text="Risky")
        fig.update_layout(title='Current Ratio')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=bs_pd['label'], y=bs_pd['D_E'],
                                 mode='lines+markers', name='D/E', line=dict(color='#A23B72', width=2)))
        fig.update_layout(title='Debt-to-Equity Ratio')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        asset_cols = ['cash_and_equivalents', 'accounts_receivable', 'inventory',
                      'property_plant_equipment', 'intangible_assets', 'goodwill']
        latest_bs = bs_pd[(bs_pd['fiscal_year'] == latest_year) & (bs_pd['fiscal_quarter'] == latest_q)]
        asset_data = latest_bs[asset_cols].melt()
        fig = px.pie(asset_data, names='variable', values='value',
                     title='Asset Composition', hole=0.4)
        st.plotly_chart(fig, use_container_width=True)

# ---- TAB 5: Cash Flow ----
with tab5:
    col1, col2 = st.columns(2)
    with col1:
        cf_pd['label'] = cf_pd['fiscal_year'].astype(str) + '-Q' + cf_pd['fiscal_quarter'].astype(str)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=cf_pd['label'], y=cf_pd['net_cash_operations']/1e6,
                             name='Operating', marker_color='#2E86AB'))
        fig.add_trace(go.Bar(x=cf_pd['label'], y=cf_pd['net_cash_investing']/1e6,
                             name='Investing', marker_color='#E74C3C'))
        fig.add_trace(go.Bar(x=cf_pd['label'], y=cf_pd['net_cash_financing']/1e6,
                             name='Financing', marker_color='#F18F01'))
        fig.update_layout(title='Cash Flow by Activity ($M)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        cf_yearly = cf_pd.groupby('fiscal_year').agg(
            Op_CF=('net_cash_operations', 'sum'),
            Capex=('capital_expenditures', 'sum'),
            Net_Income=('net_income', 'sum')
        ).reset_index()
        cf_yearly['FCF'] = cf_yearly['Op_CF'] + cf_yearly['Capex']
        fig = go.Figure()
        fig.add_trace(go.Bar(x=cf_yearly['fiscal_year'], y=cf_yearly['Op_CF']/1e6,
                             name='Operating CF', marker_color='#2E86AB'))
        fig.add_trace(go.Bar(x=cf_yearly['fiscal_year'], y=cf_yearly['FCF']/1e6,
                             name='Free Cash Flow', marker_color='#27AE60'))
        fig.add_trace(go.Scatter(x=cf_yearly['fiscal_year'], y=cf_yearly['Net_Income']/1e6,
                                 mode='lines+markers', name='Net Income', line=dict(color='#E74C3C', width=2)))
        fig.update_layout(title='Operating CF vs Net Income vs FCF ($M)')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(cf_yearly, x='fiscal_year', y='Capex',
                     title='Capital Expenditures by Year',
                     labels={'Capex': 'CapEx ($)', 'fiscal_year': 'Year'},
                     color='Capex', color_continuous_scale='Oranges')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        cf_pd['FCF_Margin'] = (cf_pd['net_cash_operations'] + cf_pd['capital_expenditures']) / cf_pd['net_income'] * 100
        fig = px.line(cf_pd, x='label', y='FCF_Margin', markers=True,
                      title='FCF as % of Net Income',
                      labels={'FCF_Margin': 'FCF / NI %', 'label': 'Quarter'})
        fig.add_hline(y=100, line_dash="dash", line_color="green", annotation_text="100%")
        st.plotly_chart(fig, use_container_width=True)

# ---- TAB 6: Turnover & Efficiency ----
with tab6:
    merged_bs = bs_pd.merge(is_pd[['period_id', 'revenue', 'cost_of_goods_sold']], on='period_id',
                             suffixes=('_bs', '_is'))
    merged_bs['AR_Turnover'] = merged_bs['revenue'] / merged_bs['accounts_receivable']
    merged_bs['Inv_Turnover'] = merged_bs['cost_of_goods_sold'] / merged_bs['inventory']
    merged_bs['AP_Turnover'] = merged_bs['cost_of_goods_sold'] / merged_bs['accounts_payable']
    merged_bs['DSO'] = 365 / merged_bs['AR_Turnover']
    merged_bs['DIO'] = 365 / merged_bs['Inv_Turnover']
    merged_bs['DPO'] = 365 / merged_bs['AP_Turnover']
    merged_bs['CCC'] = merged_bs['DSO'] + merged_bs['DIO'] - merged_bs['DPO']
    merged_bs['WC'] = merged_bs['total_current_assets'] - merged_bs['total_current_liabilities']
    merged_bs['WC_Turnover'] = merged_bs['revenue'] / merged_bs['WC']

    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=merged_bs['label'], y=merged_bs['AR_Turnover'],
                                 mode='lines+markers', name='AR Turnover', line=dict(color='#3498DB', width=2)))
        fig.add_trace(go.Scatter(x=merged_bs['label'], y=merged_bs['Inv_Turnover'],
                                 mode='lines+markers', name='Inventory Turnover', line=dict(color='#27AE60', width=2)))
        fig.update_layout(title='Asset Turnover Ratios (x)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=merged_bs['label'], y=merged_bs['DSO'],
                                 mode='lines+markers', name='DSO (Days)', line=dict(color='#E74C3C', width=2)))
        fig.add_trace(go.Scatter(x=merged_bs['label'], y=merged_bs['DIO'],
                                 mode='lines+markers', name='DIO (Days)', line=dict(color='#F39C12', width=2)))
        fig.add_trace(go.Scatter(x=merged_bs['label'], y=merged_bs['DPO'],
                                 mode='lines+markers', name='DPO (Days)', line=dict(color='#8E44AD', width=2)))
        fig.update_layout(title='Days Sales Outstanding, Inventory, Payable')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=merged_bs['label'], y=merged_bs['CCC'],
                                 mode='lines+markers', name='CCC', line=dict(color='#E67E22', width=3)))
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        fig.update_layout(title='Cash Conversion Cycle (Days)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=merged_bs['label'], y=merged_bs['WC']/1e6, name='Working Capital',
                             marker_color='#3498DB'))
        fig.add_trace(go.Scatter(x=merged_bs['label'], y=merged_bs['WC_Turnover'],
                                 mode='lines+markers', name='WC Turnover (x)',
                                 line=dict(color='#E74C3C', width=2), yaxis='y2'))
        fig.update_layout(title='Working Capital ($M) & Turnover',
                          yaxis=dict(title='Working Capital ($M)'),
                          yaxis2=dict(title='Turnover (x)', overlaying='y', side='right'))
        st.plotly_chart(fig, use_container_width=True)

    # Asset cost efficiency
    cf_pd_labeled = cf_df.merge(periods, on='period_id')
    cf_pd_labeled['label'] = cf_pd_labeled['fiscal_year'].astype(str) + '-Q' + cf_pd_labeled['fiscal_quarter'].astype(str)
    asset_base = bs_pd.merge(cf_pd_labeled[['period_id', 'capital_expenditures', 'depreciation_amortization']],
                              on='period_id', suffixes=('_bs', '_cf'))
    asset_eff = asset_base.merge(is_pd[['period_id', 'revenue', 'cost_of_goods_sold']], on='period_id')
    asset_eff['label'] = asset_eff['fiscal_year'].astype(str) + '-Q' + asset_eff['fiscal_quarter'].astype(str)
    asset_eff['Capex_Rev'] = abs(asset_eff['capital_expenditures']) / asset_eff['revenue'] * 100
    asset_eff['Capex_Depr'] = abs(asset_eff['capital_expenditures']) / asset_eff['depreciation_amortization']
    asset_eff['PPE_Turn'] = asset_eff['revenue'] / asset_eff['property_plant_equipment']
    asset_eff['Asset_Turn'] = asset_eff['revenue'] / asset_eff['total_assets']

    st.subheader("Asset Cost & Efficiency")
    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=asset_eff['label'], y=asset_eff['Capex_Rev'],
                                 mode='lines+markers', name='Capex/Revenue %', line=dict(color='#E67E22', width=2)))
        fig.update_layout(title='Capital Expenditure as % of Revenue')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=asset_eff['label'], y=asset_eff['Capex_Depr'],
                                 mode='lines+markers', name='Capex/Depr', line=dict(color='#3498DB', width=2)))
        fig.add_hline(y=1.0, line_dash="dash", line_color="red", annotation_text="Maintenance = 1.0")
        fig.update_layout(title='Capex / Depreciation Ratio (>1 = Growth)')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=asset_eff['label'], y=asset_eff['PPE_Turn'],
                                 mode='lines+markers', name='PPE Turnover', line=dict(color='#27AE60', width=2)))
        fig.update_layout(title='PP&E Turnover (Revenue / Net PPE)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=asset_eff['label'], y=asset_eff['Asset_Turn'],
                                 mode='lines+markers', name='Asset Turnover', line=dict(color='#8E44AD', width=2)))
        fig.update_layout(title='Asset Turnover (Revenue / Total Assets)')
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Capex vs Depreciation")
    cf_yearly = cf_pd_labeled.groupby('fiscal_year').agg(
        Capex=('capital_expenditures', 'sum'),
        Depreciation=('depreciation_amortization', 'sum')
    ).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=cf_yearly['fiscal_year']-0.12, y=abs(cf_yearly['Capex'])/1e6,
                         name='Capex', marker_color='#E67E22', width=0.2))
    fig.add_trace(go.Bar(x=cf_yearly['fiscal_year']+0.12, y=cf_yearly['Depreciation']/1e6,
                         name='Depreciation', marker_color='#3498DB', width=0.2))
    fig.update_layout(title='Capital Expenditures vs Depreciation ($M)')
    st.plotly_chart(fig, use_container_width=True)

# ---- TAB 7: Growth & Segments ----
with tab7:
    col1, col2 = st.columns(2)
    with col1:
        seg_data = seg_pd.groupby(['fiscal_year', 'segment_name'])['revenue'].sum().reset_index()
        seg_pivot = seg_data.pivot(index='fiscal_year', columns='segment_name', values='revenue').fillna(0)
        fig = go.Figure()
        for seg in seg_pivot.columns:
            fig.add_trace(go.Bar(name=seg, x=seg_pivot.index, y=seg_pivot[seg]/1e6))
        fig.update_layout(title='Revenue by Segment ($M)', barmode='stack')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        reg_data = seg_pd.groupby(['fiscal_year', 'region'])['revenue'].sum().reset_index()
        fig = px.line(reg_data, x='fiscal_year', y='revenue', color='region',
                      markers=True, title='Revenue by Region',
                      labels={'revenue': 'Revenue ($)', 'fiscal_year': 'Year'})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Growth Decomposition")
    col1, col2 = st.columns(2)
    with col1:
        is_sorted = is_pd.sort_values(['fiscal_year', 'fiscal_quarter'])
        is_sorted['TTM_Rev'] = is_sorted['revenue'].rolling(4, min_periods=4).sum()
        is_sorted['TTM_NI'] = is_sorted['net_income'].rolling(4, min_periods=4).sum()
        is_sorted['TTM_Rev_G'] = is_sorted['TTM_Rev'].pct_change(4) * 100
        is_sorted['TTM_NI_G'] = is_sorted['TTM_NI'].pct_change(4) * 100
        ttm = is_sorted.dropna(subset=['TTM_Rev_G'])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=ttm['label'], y=ttm['TTM_Rev_G'],
                                 mode='lines+markers', name='TTM Revenue Growth',
                                 line=dict(color='#3498DB', width=2)))
        fig.add_trace(go.Scatter(x=ttm['label'], y=ttm['TTM_NI_G'],
                                 mode='lines+markers', name='TTM Net Income Growth',
                                 line=dict(color='#E74C3C', width=2)))
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        fig.update_layout(title='Trailing Twelve Months Growth Rates (%)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        seg_data = seg_pd.groupby(['fiscal_year', 'segment_name'])['revenue'].sum().reset_index()
        seg_pivot = seg_data.pivot(index='fiscal_year', columns='segment_name', values='revenue').fillna(0)
        seg_pct = seg_pivot.div(seg_pivot.sum(axis=1), axis=0) * 100
        fig = go.Figure()
        for seg in seg_pct.columns:
            fig.add_trace(go.Bar(name=seg, x=seg_pct.index, y=seg_pct[seg]))
        fig.update_layout(title='Revenue Mix % by Segment', barmode='stack', yaxis_tickformat='.1f')
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        rat_pd['label'] = rat_pd['fiscal_year'].astype(str) + '-Q' + rat_pd['fiscal_quarter'].astype(str)
        fig = go.Figure()
        for col, color, name in [('return_on_equity_pct', '#A23B72', 'ROE'),
                                  ('return_on_assets_pct', '#2E86AB', 'ROA')]:
            fig.add_trace(go.Scatter(x=rat_pd['label'], y=rat_pd[col],
                                     mode='lines+markers', name=name, line=dict(color=color, width=2)))
        fig.update_layout(title='Return Metrics (ROE & ROA) %', yaxis_tickformat='.1f')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=rat_pd['label'], y=rat_pd['revenue_growth_pct'],
                                 mode='lines+markers', name='Revenue Growth',
                                 line=dict(color='#2E86AB', width=2)))
        fig.add_trace(go.Scatter(x=rat_pd['label'], y=rat_pd['net_income_growth_pct'],
                                 mode='lines+markers', name='Net Income Growth',
                                 line=dict(color='#E74C3C', width=2)))
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        fig.update_layout(title='Quarterly Growth Rates (%)', yaxis_tickformat='.1f')
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("All Financial Ratios")
    display_rat = rat_pd[['fiscal_year', 'fiscal_quarter', 'gross_margin_pct',
                          'operating_margin_pct', 'net_margin_pct', 'return_on_equity_pct',
                          'return_on_assets_pct', 'current_ratio', 'debt_to_equity',
                          'revenue_growth_pct', 'net_income_growth_pct']]
    st.dataframe(display_rat.round(2), use_container_width=True, hide_index=True,
                 column_config={
                     'gross_margin_pct': st.column_config.NumberColumn(format="%.1f%%"),
                     'operating_margin_pct': st.column_config.NumberColumn(format="%.1f%%"),
                     'net_margin_pct': st.column_config.NumberColumn(format="%.1f%%"),
                     'return_on_equity_pct': st.column_config.NumberColumn(format="%.1f%%"),
                     'return_on_assets_pct': st.column_config.NumberColumn(format="%.1f%%"),
                     'current_ratio': st.column_config.NumberColumn(format="%.2f"),
                     'debt_to_equity': st.column_config.NumberColumn(format="%.2f"),
                     'revenue_growth_pct': st.column_config.NumberColumn(format="%.1f%%"),
                     'net_income_growth_pct': st.column_config.NumberColumn(format="%.1f%%"),
                 })

st.divider()
st.caption(f"Financial Performance Dashboard | Data: FY {is_pd['fiscal_year'].min()}-{is_pd['fiscal_year'].max()} | Generated for demo purposes")
