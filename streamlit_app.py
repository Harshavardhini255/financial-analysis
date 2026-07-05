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

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["P&L Overview", "Profitability", "Balance Sheet", "Cash Flow", "Segments & Ratios"]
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

# ---- TAB 3: Balance Sheet ----
with tab3:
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

# ---- TAB 4: Cash Flow ----
with tab4:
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

# ---- TAB 5: Segments & Ratios ----
with tab5:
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
