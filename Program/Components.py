import streamlit as st

def range_control(top_df, label, column_name, is_int=False):
    """
    Renders minimum and maximum threshold text inputs inside a unified block element.
    """
    if column_name not in top_df.columns:
        return None, None
    
    col_data = top_df[column_name].dropna()
    if col_data.empty:
        d_min, d_max = (0, 100) if is_int else (0.0, 100.0)
    else:
        d_min = int(col_data.min()) if is_int else float(col_data.min())
        d_max = int(col_data.max()) if is_int else float(col_data.max())

    st.write(f"**{label}**")
    c1, c2 = st.columns(2)
    with c1:
        v_min = st.number_input("Min", value=d_min, key=f"{column_name}_min", step=1 if is_int else 0.1, format="%d" if is_int else "%.1f")
    with c2:
        v_max = st.number_input("Max", value=d_max, key=f"{column_name}_max", step=1 if is_int else 0.1, format="%d" if is_int else "%.1f")
    return v_min, v_max