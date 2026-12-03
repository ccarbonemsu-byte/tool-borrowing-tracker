
import streamlit as st
import pandas as pd

# ---------- CONFIG ----------
st.set_page_config(page_title="Tool Borrowing Tracker", layout="wide")
# ---------- CUSTOM STYLE (blue and red) ----------
st.markdown("""
<style>
h1 {
    color: #FFFFFF;
    border-bottom: 4px solid #E63946;
    padding-bottom: 8px;
}
[data-testid="stMetric"] {
    background-color: #12305C;
    border-left: 6px solid #E63946;
    padding: 12px 16px;
    border-radius: 8px;
}
[data-testid="stSidebar"] {
    border-right: 3px solid #E63946;
}
</style>
""", unsafe_allow_html=True)
COLUMNS = ["Tool ID", "Tool Name", "Status", "Borrower", "Quantity", "Date"]
STATUS_OPTIONS = ["Available", "Borrowed", "Damaged"]

# ---------- SESSION STATE ----------
if "records" not in st.session_state:
    st.session_state.records = []


# ---------- FUNCTIONS ----------
def validate_entry(tool_name, status, borrower, quantity):
    """Return a list of error messages (empty list means valid)."""
    errors = []
    if not tool_name.strip():
        errors.append("Tool name cannot be blank.")
    if quantity <= 0:
        errors.append("Quantity must be greater than zero.")
    if status == "Borrowed" and not borrower.strip():
        errors.append("Borrower name is required when status is Borrowed.")
    return errors


def generate_tool_id(records):
    """Create the next ID like T-001, T-002."""
    return f"T-{len(records) + 1:03d}"


def count_by_status(records):
    """Loop through records and total the quantity per status."""
    counts = {"Available": 0, "Borrowed": 0, "Damaged": 0}
    for rec in records:
        if rec["Status"] in counts:
            counts[rec["Status"]] += rec["Quantity"]
    return counts


def filter_records(df, search_text, statuses):
    """Filter the DataFrame by search text and selected statuses."""
    if search_text.strip():
        mask = (
            df["Tool Name"].str.contains(search_text, case=False, na=False)
            | df["Borrower"].str.contains(search_text, case=False, na=False)
        )
        df = df[mask]
    if statuses:
        df = df[df["Status"].isin(statuses)]
    return df


# ---------- SIDEBAR ----------
st.sidebar.header("How to use")
st.sidebar.write("1. Add tools in **Data Entry**.")
st.sidebar.write("2. View, search, and export in **Records**.")
st.sidebar.write("3. See totals and charts in **Dashboard**.")

# ---------- LAYOUT ----------
st.title("🔧 Workshop Tool Borrowing Tracker")
tab_dash, tab_entry, tab_records, tab_about = st.tabs(
    ["Dashboard", "Data Entry", "Records", "About"]
)

# ---------- DASHBOARD ----------
with tab_dash:
    st.subheader("System Overview")
    counts = count_by_status(st.session_state.records)
    total_records = len(st.session_state.records)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Records", total_records)
    m2.metric("Available", counts["Available"])
    m3.metric("Borrowed", counts["Borrowed"])
    m4.metric("Damaged", counts["Damaged"])

    if total_records == 0:
        st.info("Add records to see the chart.")
    else:
        st.write("**Tools by Status**")
        chart_df = pd.DataFrame({
            "Status": list(counts.keys()),
            "Quantity": list(counts.values()),
        }).set_index("Status")
        st.bar_chart(chart_df, color="#E63946")

# ---------- DATA ENTRY ----------
with tab_entry:
    st.subheader("Add a Tool Record")
    with st.form("entry_form", clear_on_submit=True):
        tool_name = st.text_input("Tool / Instrument Name")
        status = st.selectbox("Status", STATUS_OPTIONS)
        borrower = st.text_input("Borrower Name (required if Borrowed)")
        quantity = st.number_input("Quantity (pcs)", min_value=0, value=1, step=1)
        submitted = st.form_submit_button("Add Record")

    if submitted:
        errors = validate_entry(tool_name, status, borrower, quantity)
        if errors:
            for err in errors:
                st.error(err)
        else:
            st.session_state.records.append({
                "Tool ID": generate_tool_id(st.session_state.records),
                "Tool Name": tool_name.strip(),
                "Status": status,
                "Borrower": borrower.strip() if status == "Borrowed" else "-",
                "Quantity": int(quantity),
                "Date": pd.Timestamp.now().strftime("%Y-%m-%d"),
            })
            st.success(f"{tool_name.strip()} added successfully!")

    st.divider()
    st.subheader("Return a Tool")
    borrowed_ids = [r["Tool ID"] for r in st.session_state.records
                    if r["Status"] == "Borrowed"]
    if not borrowed_ids:
        st.info("No borrowed tools to return.")
    else:
        chosen = st.selectbox("Select Tool ID to return", borrowed_ids)
        if st.button("Mark as Returned"):
            for rec in st.session_state.records:
                if rec["Tool ID"] == chosen:
                    rec["Status"] = "Available"
                    rec["Borrower"] = "-"
            st.success(f"{chosen} marked as Available.")
            st.rerun()

# ---------- RECORDS ----------
with tab_records:
    st.subheader("All Records")

    if not st.session_state.records:
        st.info("No records yet. Add one in the Data Entry tab.")
    else:
        df = pd.DataFrame(st.session_state.records, columns=COLUMNS)

        col1, col2 = st.columns(2)
        search_text = col1.text_input("Search by tool or borrower")
        statuses = col2.multiselect("Filter by status", STATUS_OPTIONS)

        filtered = filter_records(df, search_text, statuses)
        if filtered.empty:
            st.warning("No records match your search.")
        else:
            st.dataframe(filtered)

        st.download_button(
            "⬇️ Download CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="tool_records.csv",
            mime="text/csv",
        )

    st.divider()
    st.subheader("Reload Saved Records (Optional)")
    uploaded = st.file_uploader("Upload a CSV exported earlier", type="csv")
    if uploaded is not None:
        try:
            new_df = pd.read_csv(uploaded)
            if list(new_df.columns) != COLUMNS:
                st.error("CSV columns do not match the expected format.")
            elif st.button("Load these records"):
                st.session_state.records = new_df.to_dict("records")
                st.success("Records loaded!")
                st.rerun()
        except Exception:
            st.error("Could not read that file. Make sure it is a valid CSV.")

# ---------- ABOUT ----------
with tab_about:
    st.subheader("About This System")
    st.write("Tracks workshop tools, who borrowed them, and their condition.")
    st.markdown("**Developer:** Christian Carbo, Nathalie Grace Gilaga, Ivy Marie Bayarcal")
    st.caption("BES 212 – Computer Fundamentals and Programming")