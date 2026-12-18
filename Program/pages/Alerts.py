import streamlit as st
import pandas as pd
import os

# Define the exact path to your alerts CSV
ALERTS_PATH = r"C:\Users\ajgho\Stocks Program\CSV\Alerts.csv"

st.set_page_config(page_title="Price Alerts", layout="wide")
st.title("Price Alerts")

# --- LOAD DATA ---
def load_alerts():
    if os.path.exists(ALERTS_PATH):
        return pd.read_csv(ALERTS_PATH)
    else:
        # Fallback empty dataframe if file ever goes missing
        return pd.DataFrame(columns=['Ticker', 'Notes', 'Target', 'Target Price', 'Current Price'])

alerts_df = load_alerts()

st.write("Edit your target prices, conditions, and notes below. **Check the Delete box and click Save Alert Changes to remove an alert.** **Current Price** is locked because it is updated automatically by your backend script.")

# --- ADD TEMPORARY DELETE COLUMN ---
alerts_df.insert(0, "Delete", False)

# --- ALERTS EDITOR ---
edited_alerts = st.data_editor(
    alerts_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Delete": st.column_config.CheckboxColumn("Delete", default=False),
        "Ticker": st.column_config.TextColumn("Ticker", required=True),
        "Notes": st.column_config.TextColumn("Notes"),
        "Target": st.column_config.SelectboxColumn(
            "Condition",
            options=["Higher Than", "Lower Than"],
            required=True
        ),
        "Target Price": st.column_config.NumberColumn("Target Price", format="%.2f", required=True),
        "Current Price": st.column_config.NumberColumn("Current Price", disabled=True) 
    },
    key="alerts_editor"
)

# Save button for changes/deletions made in the table above
if st.button("Save Alert Changes", type="primary", use_container_width=True):
    try:
        # 1. Filter out the rows where the user checked 'Delete'
        alerts_to_save = edited_alerts[edited_alerts['Delete'] == False].copy()
        
        # 2. Drop the temporary 'Delete' column so it doesn't corrupt your CSV
        alerts_to_save = alerts_to_save.drop(columns=['Delete'])
        
        # 3. Save the clean data to CSV
        alerts_to_save.to_csv(ALERTS_PATH, index=False)
        st.success("Alerts saved successfully!")
        st.rerun()
    except Exception as e:
        st.error(f"Failed to save alerts: {e}")

st.divider()

# --- ADD NEW ALERT FORM ---
with st.expander("New Alert"):
    with st.form("new_alert_form", clear_on_submit=True):
        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            new_ticker = st.text_input("Ticker").upper()
        with c2:
            new_target = st.selectbox("Condition", ["Higher Than", "Lower Than"])
        with c3:
            new_price = st.number_input("Target Price", min_value=0.0, format="%.2f")
        
        new_notes = st.text_input("Notes")
        
        submit_new = st.form_submit_button("Add Alert")
        
        if submit_new:
            if new_ticker.strip() == "":
                st.error("Ticker is required.")
            else:
                # Load a fresh copy from disk to avoid accidentally saving the UI "Delete" column
                current_alerts = load_alerts()
                
                new_row = pd.DataFrame({
                    "Ticker": [new_ticker],
                    "Notes": [new_notes],
                    "Target": [new_target],
                    "Target Price": [new_price],
                    "Current Price": [None] 
                })
                
                updated_alerts = pd.concat([current_alerts, new_row], ignore_index=True)
                updated_alerts.to_csv(ALERTS_PATH, index=False)
                st.success(f"Added alert for {new_ticker}!")
                st.rerun()