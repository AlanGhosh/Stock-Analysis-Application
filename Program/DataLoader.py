import os
import numpy as np
import pandas as pd
import streamlit as st

CSV_DIR = r"C:\Users\ajgho\Stocks Program\CSV"
RATINGS_PATH = os.path.join(CSV_DIR, "Ratings.csv")
INFO_PATH = os.path.join(CSV_DIR, "Info.csv")
DAILY_REPORT_PATH = os.path.join(CSV_DIR, "DailyReport.csv")
DATA_DUMP_PATH = os.path.join(CSV_DIR, "DataDump.csv")
ALERTS_PATH = os.path.join(CSV_DIR, "Alerts.csv")

@st.cache_data
def load_data():
    try:
        df_ratings = pd.read_csv(RATINGS_PATH) if os.path.exists(RATINGS_PATH) else pd.DataFrame(columns=['Ticker', 'Rating', 'Comment', 'Date'])
        df_info = pd.read_csv(INFO_PATH) if os.path.exists(INFO_PATH) else pd.DataFrame(columns=['Ticker'])
        df_daily = pd.read_csv(DAILY_REPORT_PATH) if os.path.exists(DAILY_REPORT_PATH) else pd.DataFrame(columns=['Ticker'])
        df_dump = pd.read_csv(DATA_DUMP_PATH) if os.path.exists(DATA_DUMP_PATH) else pd.DataFrame(columns=['Ticker', 'Entry_Date'])
        df_alerts = pd.read_csv(ALERTS_PATH) if os.path.exists(ALERTS_PATH) else pd.DataFrame(columns=['Ticker', 'Notes', 'Target', 'Target Price'])

        df_ratings['Rating'] = pd.to_numeric(df_ratings['Rating'], errors='coerce')

        top_df = pd.merge(df_info, df_daily, on='Ticker', how='outer')
        top_df = pd.merge(top_df, df_ratings, on='Ticker', how='outer')
        
        # Merge alert columns into the master dataframe
        if not df_alerts.empty:
            alert_subset = df_alerts[['Ticker', 'Notes', 'Target', 'Target Price']].copy()
            top_df = pd.merge(top_df, alert_subset, on='Ticker', how='outer')

        if 'Target Price' in top_df.columns:
            top_df['Target Price'] = pd.to_numeric(top_df['Target Price'], errors='coerce')
        
        non_buy_cols = ['Hold', 'Underperform', 'Sell']
        available_nb = [c for c in non_buy_cols if c in top_df.columns]
        top_df['Total_Non_Buy'] = top_df[available_nb].fillna(0).sum(axis=1) if available_nb else 0
        
        analyst_cols = ['Strong_Buy', 'Buy', 'Hold', 'Underperform', 'Sell']
        available_analysts = [c for c in analyst_cols if c in top_df.columns]
        if available_analysts:
            for col in available_analysts:
                top_df[col] = pd.to_numeric(top_df[col], errors='coerce').fillna(0)
            top_df['Analyst_Sum'] = top_df[available_analysts].sum(axis=1)
        else:
            top_df['Analyst_Sum'] = 0

        # Age Calculation (Current Year 2026)
        current_year = 2026
        if 'Birth' in top_df.columns:
            top_df['Birth'] = pd.to_datetime(top_df['Birth'], errors='coerce')
            top_df['Age'] = (current_year - top_df['Birth'].dt.year).fillna(0).astype(int)

        momentum_cols = [c for c in top_df.columns if 'Gain%' in c or 'R2' in c or '/Curr' in c]
        for col in momentum_cols:
            top_df[col] = pd.to_numeric(top_df[col], errors='coerce')

        numeric_cols = top_df.select_dtypes(include=[np.number]).columns
        top_df[numeric_cols] = top_df[numeric_cols].round(1)

        if 'Entry_Date' in df_dump.columns:
            df_dump['Entry_Date'] = pd.to_datetime(df_dump['Entry_Date'], errors='coerce')
            
        return top_df, df_dump
    except Exception as e:
        st.error(f"Error loading files: {e}")
        return pd.DataFrame(), pd.DataFrame()