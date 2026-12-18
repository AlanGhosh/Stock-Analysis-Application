import pandas as pd
from datetime import datetime
import streamlit as st
from DataLoader import RATINGS_PATH

def reset_filters():
    """Clears all session filtering states back to baseline values."""
    st.session_state['ticker_search'] = ""
    st.session_state['only_buys'] = False
    st.session_state['exclude_hc'] = False
    st.session_state['selected_ticker'] = None
    st.session_state['sort_col'] = 'Ticker'
    st.session_state['sort_order'] = 'Ascending'
    for key in list(st.session_state.keys()):
        if "_min" in key or "_max" in key:
            del st.session_state[key]

def update_single_ticker(sel_ticker, new_rating, new_comment):
    """Saves structural adjustments for a single targeted security."""
    try:
        master_ratings = pd.read_csv(RATINGS_PATH)
        curr_t = datetime.now().strftime('%m/%d/%Y %H:%M')
        if sel_ticker not in master_ratings['Ticker'].values:
            master_ratings = pd.concat([master_ratings, pd.DataFrame({'Ticker': [sel_ticker]})], ignore_index=True)
        master_ratings.loc[master_ratings['Ticker'] == sel_ticker, ['Rating', 'Comment', 'Date']] = [new_rating, new_comment, curr_t]
        master_ratings.to_csv(RATINGS_PATH, index=False)
        st.success(f"Updated {sel_ticker}!")
        st.cache_data.clear()
        st.rerun()
    except Exception as e:
        st.error(f"Save failed: {e}")

def save_global_edits(display_table):
    """Parses structural cell edits from data editor frame to persistence layers."""
    try:
        edits = st.session_state["top_table_editor"]["edited_rows"]
        if edits:
            master_ratings = pd.read_csv(RATINGS_PATH)
            curr_t = datetime.now().strftime('%m/%d/%Y %H:%M')
            for row_idx, changes in edits.items():
                ticker = display_table.iloc[row_idx]['Ticker']
                if ticker not in master_ratings['Ticker'].values:
                    master_ratings = pd.concat([master_ratings, pd.DataFrame({'Ticker': [ticker]})], ignore_index=True)
                for col in ['Rating', 'Comment']:
                    if col in changes: 
                        master_ratings.loc[master_ratings['Ticker'] == ticker, col] = changes[col]
                master_ratings.loc[master_ratings['Ticker'] == ticker, 'Date'] = curr_t
            master_ratings.to_csv(RATINGS_PATH, index=False)
            st.success("Saved!")
            st.cache_data.clear()
            st.rerun()
    except Exception as e: 
        st.error(f"Global save failed: {e}")