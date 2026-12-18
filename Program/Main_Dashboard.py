import streamlit as st
import pandas as pd
import numpy as np
from DataLoader import load_data
from Components import range_control
import Actions

# --- PAGE CONFIG ---
st.set_page_config(page_title="Stock Analysis Dashboard", layout="wide")

# Initialize and pull underlying dataset frames
top_df, df_dump = load_data()

if 'selected_ticker' not in st.session_state:
    st.session_state['selected_ticker'] = None

if 'ticker_search' not in st.session_state:
    Actions.reset_filters()

# --- DETECT COLUMN GROUPS ---
gain_cols = [c for c in top_df.columns if 'Gain%' in c]
r2_cols = [c for c in top_df.columns if 'R2' in c]
posweek_cols = [c for c in top_df.columns if 'PosWeekRatio' in c or 'posweekratio' in c.lower()]

# Define explicit column mapping categories
info_cols = ['Name', 'Sector', 'Industry']
analyst_rec_cols = ['Strong_Buy', 'Buy', 'Hold', 'Underperform', 'Sell', 'Strong Buy', 'Analyst_Sum']
analyst_target_cols = ['Target_Low', 'Target_Avg', 'Target_High', 'Low/Curr', 'Average/Curr', 'High/Curr']
alert_cols = ['Notes', 'Target', 'Target Price']

general_cols = ['Rating', 'Age', 'Comment', 'Date']
target_cols = ['Low/Curr', 'Average/Curr', 'High/Curr']

with st.sidebar:
    st.header("Dashboard Controls")
    st.button("Clear All Filters", on_click=Actions.reset_filters)
    search_query = st.text_input("Search Ticker", key='ticker_search')
    
    # --- SORTING CONTROLS ---
    st.divider()
    st.write("**Sorting**")
    sort_options = ['Ticker', 'Rating', 'Age', 'Analyst_Sum', 'Low/Curr', 'Average/Curr', 'High/Curr']
    sort_options += gain_cols + r2_cols + posweek_cols
    
    sort_options = [c for c in sort_options if c in top_df.columns]
    
    sort_col = st.selectbox("Sort By", options=sort_options, key='sort_col')
    sort_order = st.radio("Order", options=['Ascending', 'Descending'], key='sort_order')
    
    st.divider()
    only_buys = st.checkbox("Show Only No Non-Buys", key='only_buys')
    exclude_hc = st.checkbox("Exclude Healthcare Stocks", key='exclude_hc')
    
    # --- VISIBILITY TOGGLES (HIDE/SHOW CATEGORIES) ---
    st.divider()
    st.write("**Column Visibility**")
    hide_info = st.checkbox("Hide Info Columns")
    hide_general = st.checkbox("Hide General Columns")
    hide_target = st.checkbox("Hide Target Columns")
    hide_analyst_rec = st.checkbox("Hide Analyst Recommendation Columns")
    hide_analyst_targets = st.checkbox("Hide Analyst Targets Columns")
    hide_gain = st.checkbox("Hide Gain% Columns")
    hide_r2 = st.checkbox("Hide R2 Columns")
    hide_posweek = st.checkbox("Hide PosWeekRatio Columns")
    hide_alerts = st.checkbox("Hide Alert Columns")
    st.divider()

    # --- CATEGORIZED FILTERS ---
    with st.expander("General Filters"):
        r_min, r_max = range_control(top_df, "Rating", "Rating")
        a_min, a_max = range_control(top_df, "Analyst Count", "Analyst_Sum", is_int=True)
        age_min, age_max = range_control(top_df, "Age", "Age", is_int=True)

    with st.expander("Target Filters"):
        lc_min, lc_max = range_control(top_df, "Low/Curr", "Low/Curr")
        ac_min, ac_max = range_control(top_df, "Average/Curr", "Average/Curr")
        hc_min, hc_max = range_control(top_df, "High/Curr", "High/Curr")
        
    with st.expander("Gain% Filters"):
        gain_filters = {}
        for col in gain_cols:
            gain_filters[col] = range_control(top_df, col, col)

    with st.expander("R2 Filters"):
        r2_filters = {}
        for col in r2_cols:
            r2_filters[col] = range_control(top_df, col, col)

    with st.expander("PosWeekRatio Filters"):
        posweek_filters = {}
        for col in posweek_cols:
            posweek_filters[col] = range_control(top_df, col, col)

# --- APPLY FILTERS & SORTING ---
filtered_top = top_df.copy()

if search_query:
    # When searching, filter strictly to matching tickers
    filtered_top = filtered_top[filtered_top['Ticker'].str.contains(search_query, case=False, na=False)]
else:
    # When not searching, apply normal range and category filters (with .isna() support so missing data isn't hidden)
    filtered_top = filtered_top[filtered_top['Rating'].fillna(0).between(r_min, r_max)]
    filtered_top = filtered_top[filtered_top['Analyst_Sum'].between(a_min, a_max)]
    filtered_top = filtered_top[filtered_top['Age'].between(age_min, age_max)]

    if lc_min is not None: filtered_top = filtered_top[filtered_top['Low/Curr'].isna() | filtered_top['Low/Curr'].between(lc_min, lc_max)]
    if ac_min is not None: filtered_top = filtered_top[filtered_top['Average/Curr'].isna() | filtered_top['Average/Curr'].between(ac_min, ac_max)]
    if hc_min is not None: filtered_top = filtered_top[filtered_top['High/Curr'].isna() | filtered_top['High/Curr'].between(hc_min, hc_max)]

    for col, (v_min, v_max) in gain_filters.items():
        filtered_top = filtered_top[filtered_top[col].isna() | filtered_top[col].between(v_min, v_max)]

    for col, (v_min, v_max) in r2_filters.items():
        filtered_top = filtered_top[filtered_top[col].isna() | filtered_top[col].between(v_min, v_max)]

    for col, (v_min, v_max) in posweek_filters.items():
        filtered_top = filtered_top[filtered_top[col].isna() | filtered_top[col].between(v_min, v_max)]

    if only_buys: filtered_top = filtered_top[filtered_top['Total_Non_Buy'] == 0]
    if exclude_hc: filtered_top = filtered_top[filtered_top['Sector'] != "Healthcare"]

filtered_top = filtered_top.sort_values(by=sort_col, ascending=(sort_order == 'Ascending'))
# --- MAIN TABLE ELEMENT ASSEMBLY ---
col_head1, col_head2 = st.columns([0.8, 0.2])
with col_head1:
    st.subheader("Market Summary (Check Box to Select)")
with col_head2:
    save_all = st.button("Save All Edits", use_container_width=True)

display_df = filtered_top.copy()
display_df.insert(0, "Select", False)
if st.session_state['selected_ticker']:
    display_df.loc[display_df['Ticker'] == st.session_state['selected_ticker'], 'Select'] = True

base_headers = ['Select', 'Ticker', 'Name', 'Sector', 'Industry', 'Age']
edit_headers = ['Rating', 'Comment', 'Date']
other_headers = [c for c in top_df.columns if c not in base_headers + edit_headers + ['Analyst_Sum', 'Total_Non_Buy', 'Birth', 'Birth_Year', 'Age']]

display_cols = [c for c in (base_headers + edit_headers + other_headers) if c in display_df.columns]
display_table = display_df[display_cols].copy().round(1)

# FIX: Keep numeric columns strictly numeric instead of converting them to strings via global fillna
for col in display_table.columns:
    if col not in ['Select', 'Ticker', 'Name', 'Sector', 'Industry', 'Comment', 'Notes', 'Target', 'Date']:
        display_table[col] = pd.to_numeric(display_table[col], errors='coerce')

text_cols = ['Name', 'Sector', 'Industry', 'Comment', 'Notes', 'Target', 'Date']
for col in text_cols:
    if col in display_table.columns:
        display_table[col] = display_table[col].fillna("").astype(str)

read_only_cols = [col for col in display_cols if col not in ['Select', 'Rating', 'Comment']]

# --- BUILD DYNAMIC HIDDEN COLUMN CONFIGURATION ---
col_config_mapping = {
    "Select": st.column_config.CheckboxColumn("Select", default=False),
    "Age": st.column_config.NumberColumn("Age", format="%d"),
    "Rating": st.column_config.NumberColumn("Rating", format="%.1f"),
    "Target Price": st.column_config.NumberColumn("Target Price", format="%.2f")
}

for col in display_cols:
    if hide_info and col in info_cols:
        col_config_mapping[col] = None
    elif hide_general and col in general_cols:
        col_config_mapping[col] = None
    elif hide_target and col in target_cols:
        col_config_mapping[col] = None
    elif hide_analyst_rec and col in analyst_rec_cols:
        col_config_mapping[col] = None
    elif hide_analyst_targets and col in analyst_target_cols:
        col_config_mapping[col] = None
    elif hide_gain and col in gain_cols:
        col_config_mapping[col] = None
    elif hide_r2 and col in r2_cols:
        col_config_mapping[col] = None
    elif hide_posweek and col in posweek_cols:
        col_config_mapping[col] = None
    elif hide_alerts and col in alert_cols:
        col_config_mapping[col] = None

updated_table = st.data_editor(
    display_table,
    use_container_width=True,
    hide_index=True,
    disabled=read_only_cols,
    key="top_table_editor",
    column_config=col_config_mapping
)

for index, row in updated_table.iterrows():
    if row['Select'] == True and row['Ticker'] != st.session_state['selected_ticker']:
        st.session_state['selected_ticker'] = row['Ticker']
        st.rerun()

# --- QUICK EDIT AND HISTORICAL SUBPLOTS ---
if st.session_state['selected_ticker']:
    st.divider()
    sel_ticker = st.session_state['selected_ticker']
    stock_row = display_table[display_table['Ticker'] == sel_ticker].iloc[0]
    
    st.markdown(f"### Quick Edit: **{sel_ticker}**")
    qe1, qe2, qe3 = st.columns([0.2, 0.6, 0.2])

    with qe1:
        curr_val = 0.0
        try: curr_val = float(stock_row['Rating'])
        except: pass
        new_rating = st.number_input("Rating", value=curr_val, step=0.5, format="%.1f")
    with qe2:
        new_comment = st.text_input("Comment", value=str(stock_row['Comment']))
    with qe3:
        st.write("")
        if st.button(f"Update {sel_ticker}", use_container_width=True):
            Actions.update_single_ticker(sel_ticker, new_rating, new_comment)

    st.subheader(f"Market History: {sel_ticker}")
    hist_df = df_dump[df_dump['Ticker'] == sel_ticker].copy()
    if not hist_df.empty:
        hist_df['Entry_Date'] = hist_df['Entry_Date'].dt.strftime('%y/%m/%d')
        num_cols = hist_df.select_dtypes(include=[np.number]).columns
        hist_df[num_cols] = hist_df[num_cols].round(1)
        st.dataframe(hist_df.fillna(""), use_container_width=True, hide_index=True)

# Process broad table updates
if save_all:
    Actions.save_global_edits(display_table)