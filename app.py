import streamlit as st
import pandas as pd

st.set_page_config(page_title="Tool Borrowing Tracker", layout="wide")
st.title("🔧 Workshop Tool Borrowing Tracker")

tab_dash, tab_entry, tab_records, tab_about = st.tabs(
    ["Dashboard", "Data Entry", "Records", "About"]
)
with tab_dash:
    st.write("Dashboard coming soon")
with tab_entry:
    st.write("Data entry coming soon")
with tab_records:
    st.write("Records coming soon")
with tab_about:
    st.write("About coming soon")