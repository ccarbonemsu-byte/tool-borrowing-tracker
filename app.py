import streamlit as st
import pandas as pd

# ---------- CONFIG ----------
st.set_page_config(page_title="Tool Borrowing Tracker", page_icon="logo.jpg", layout="wide")

COLUMNS = ["Tool ID", "Tool Name", "Status", "Borrower", "Quantity", "Date"]
STATUS_OPTIONS = ["Available", "Borrowed", "Damaged"]

# ---------- CUSTOM STYLE ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stMarkdown, button, input, label {
    font-family: 'Poppins', sans-serif;
}
.stApp {
    background: radial-gradient(circle at 15% 0%, #12306b 0%, #070F22 45%),
                linear-gradient(180deg, #070F22, #050a18);
}
[data-testid="stHeader"] { background: transparent; }

/* Hero banner */
.hero {
    background: linear-gradient(120deg, #1d4ed8 0%, #0F2347 55%, #FF4D5E 140%);
    border-radius: 20px;
    padding: 28px 34px;
    margin-bottom: 18px;
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 10px 30px rgba(0,0,0,0.35);
}
.hero h1 { margin: 0; font-size: 2.1rem; font-weight: 700; color: #fff; }
.hero p  { margin: 6px 0 0 0; color: #cfdcff; font-size: 0.98rem; }
.hero .chip {
    display: inline-block; margin-top: 14px; margin-right: 8px;
    padding: 5px 14px; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
    background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2);
}
.hero .chip.red { background: #FF4D5E; border-color: #FF4D5E; }

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(29,78,216,0.35), rgba(15,35,71,0.85));
    border: 1px solid rgba(255,255,255,0.10);
    border-top: 4px solid #FF4D5E;
    border-radius: 16px;
    padding: 16px 20px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.3);
}
[data-testid="stMetricValue"] { font-weight: 700; }

/* Tabs as pills */
button[data-baseweb="tab"] {
    background: rgba(255,255,255,0.06);
    border-radius: 999px;
    padding: 8px 22px;
    margin-right: 8px;
    font-weight: 600;
}
button[data-baseweb="tab"][aria-selected="true"] {
    background: #FF4D5E;
    color: #fff;
}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F2347, #070F22);
    border-right: 2px solid #FF4D5E;
}

/* Buttons */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(90deg, #FF4D5E, #d62839);
    color: #fff; border: none; border-radius: 12px;
    padding: 8px 22px; font-weight: 600;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(255,77,94,0.45);
    color: #fff;
}

/* Form box */
[data-testid="stForm"] {
    background: rgba(15,35,71,0.6);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 16px;
    padding: 20px;
}
h2, h3 { font-weight: 600; }
.footer { text-align: center; color: #8ea4d8; font-size: 0.8rem; margin-top: 30px; }
</style>
""", unsafe_allow_html=True)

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


def color_status(value):
    """Return a CSS color style for a status cell."""
    if value == "Available":
        return "background-color: #12804a; color: white; font-weight: 600"
    elif value == "Borrowed":
        return "background-color: #1d4ed8; color: white; font-weight: 600"
    elif value == "Damaged":
        return "background-color: #d62839; color: white; font-weight: 600"
    return ""


def load_sample_data():
    """Fill the records list with demo data."""
    today = pd.Timestamp.now().strftime("%Y-%m-%d")
    samples = [
        ("Digital Multimeter", "Available", "-", 5),
        ("Vernier Caliper", "Borrowed", "Juan Dela Cruz", 2),
        ("Soldering Iron", "Damaged", "-", 1),
        ("Torque Wrench", "Borrowed", "Maria Santos", 1),
        ("Oscilloscope", "Available", "-", 3),
    ]
    records = []
    for name, status, borrower, qty in samples:
        records.append({
            "Tool ID": generate_tool_id(records),
            "Tool Name": name,
            "Status": status,
            "Borrower": borrower,
            "Quantity": qty,
            "Date": today,
        })
    st.session_state.records = records
# ---------- LOGIN ----------
USERS = {"admin": "admin123", "staff": "staff123"}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = ""


def check_login(username, password):
    """Return True if the username and password match a stored user."""
    return USERS.get(username.strip()) == password


def show_login_page():
    """Draw the login screen and handle the Login button."""
    st.markdown("""
    <style>
    [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none; }
    .block-container { padding-top: 1.5rem; max-width: 1200px; }
    .topbar { display: flex; justify-content: space-between; align-items: center;
              margin-bottom: 28px; }
    .brand { display: flex; align-items: center; gap: 14px; }
    .logo { width: 56px; height: 56px; border-radius: 50%; background: #fff;
            display: flex; align-items: center; justify-content: center;
            font-size: 1.7rem; border: 3px solid #FF4D5E; }
    .brand-name { font-size: 1.5rem; font-weight: 700; color: #fff; }
    .portal-pill { padding: 8px 20px; border-radius: 999px; font-size: 0.8rem;
                   font-weight: 700; letter-spacing: 1px; color: #ffd9dd;
                   background: rgba(255,255,255,0.08);
                   border: 1px solid rgba(255,255,255,0.2); }
    .login-title { font-size: 2rem; font-weight: 700; line-height: 1.15;
                   color: #0A1A33; margin: 0 0 8px 0; }
    .login-sub { color: #4a5a7a; font-size: 0.95rem; margin-bottom: 14px; }
    [data-testid="stForm"] {
        background: #EEF3FF; border-radius: 28px; padding: 34px 34px 26px 34px;
        border: none; border-top: 6px solid #FF4D5E;
        box-shadow: 0 20px 50px rgba(0,0,0,0.45);
    }
    [data-testid="stForm"] label p { color: #0A1A33; font-weight: 600; }
    [data-testid="stForm"] div[data-baseweb="input"] {
        background: #ffffff; border-radius: 14px; border: 1px solid #d3dcf2;
    }
    [data-testid="stForm"] input { color: #0A1A33; background: #ffffff; }
    [data-testid="stForm"] button { color: #4a5a7a; }
    [data-testid="stFormSubmitButton"] > button {
        width: 100%; padding: 12px 0; font-size: 1rem; color: #fff;
        background: linear-gradient(90deg, #1d4ed8, #0F2347);
    }
    [data-testid="stFormSubmitButton"] > button:hover {
        background: linear-gradient(90deg, #FF4D5E, #d62839); color: #fff;
    }
    </style>
    <div class="topbar">
        <div class="brand">
            <div class="logo">🔧</div>
            <div class="brand-name">Workshop Tool Borrowing Tracker</div>
        </div>
        <div class="portal-pill">🛡️ SECURE PORTAL</div>
    </div>
    """, unsafe_allow_html=True)

    try:        
        st.image("logo.jpg", width=90)
    except Exception:
        st.caption("🔧")
    left, right = st.columns([1.1, 1])
    with left:
        with st.form("login_form"):
            st.markdown('<p class="login-title">Tool Borrowing<br>Tracking System</p>'
                        '<p class="login-sub">Sign in to manage workshop tools, '
                        'borrowers, and equipment status.</p>',
                        unsafe_allow_html=True)
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password",
                                     placeholder="Enter your password")
            login_clicked = st.form_submit_button("Login  →")

        if login_clicked:
            if not username.strip() or not password:
                st.warning("Please enter both username and password.")
            elif check_login(username, password):
                st.session_state.logged_in = True
                st.session_state.user = username.strip()
                st.rerun()
            else:
                st.error("Incorrect username or password.")
        st.caption("Demo accounts: admin / admin123  or  staff / staff123")


if not st.session_state.logged_in:
    show_login_page()
    st.stop()

# ---------- SIDEBAR ----------
st.sidebar.markdown("## 🔧 Tool Tracker")
try:
    st.sidebar.image("logo.jpg", width=80)
except Exception:
    pass
st.sidebar.caption("BES 212 Final Project")
st.sidebar.write(f"👤 Logged in as **{st.session_state.user}**")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.user = ""
    st.rerun()
st.sidebar.markdown("**How to use**")
st.sidebar.write("1. Add tools in **Data Entry**.")
st.sidebar.write("2. Search and export in **Records**.")
st.sidebar.write("3. See totals in **Dashboard**.")
st.sidebar.divider()
if st.sidebar.button("Load sample data"):
    load_sample_data()
    st.rerun()
if st.sidebar.button("Clear all records"):
    st.session_state.records = []
    st.rerun()

# ---------- HERO ----------
counts = count_by_status(st.session_state.records)
total_records = len(st.session_state.records)

st.markdown(f"""
<div class="hero">
    <h1>🔧 Workshop Tool Borrowing Tracker</h1>
    <p>Know who has which tool, what is available, and what needs repair.</p>
    <span class="chip">{total_records} records</span>
    <span class="chip">{counts["Available"]} available</span>
    <span class="chip red">{counts["Damaged"]} damaged</span>
</div>
""", unsafe_allow_html=True)

# ---------- LAYOUT ----------
tab_dash, tab_entry, tab_records, tab_about = st.tabs(
    ["📊 Dashboard", "➕ Data Entry", "📋 Records", "ℹ️ About"]
)

# ---------- DASHBOARD ----------
with tab_dash:
    st.subheader("System Overview")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📦 Total Records", total_records)
    m2.metric("✅ Available", counts["Available"])
    m3.metric("🤝 Borrowed", counts["Borrowed"])
    m4.metric("⚠️ Damaged", counts["Damaged"])

    st.write("")
    if total_records == 0:
        st.info("Add records (or click **Load sample data** in the sidebar) to see the chart.")
    else:
        st.write("**Tools by Status**")
        chart_df = pd.DataFrame({
            "Status": list(counts.keys()),
            "Quantity": list(counts.values()),
        }).set_index("Status")
        st.bar_chart(chart_df, color="#FF4D5E")

# ---------- DATA ENTRY ----------
with tab_entry:
    st.subheader("Add a Tool Record")
    with st.form("entry_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        tool_name = c1.text_input("Tool / Instrument Name")
        status = c2.selectbox("Status", STATUS_OPTIONS)
        c3, c4 = st.columns(2)
        borrower = c3.text_input("Borrower Name (required if Borrowed)")
        quantity = c4.number_input("Quantity (pcs)", min_value=0, value=1, step=1)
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
            st.rerun()

# ---------- RECORDS ----------
with tab_records:
    st.subheader("All Records")

    if not st.session_state.records:
        st.info("No records yet. Add one in the Data Entry tab.")
    else:
        df = pd.DataFrame(st.session_state.records, columns=COLUMNS)

        col1, col2 = st.columns(2)
        search_text = col1.text_input("🔍 Search by tool or borrower")
        statuses = col2.multiselect("Filter by status", STATUS_OPTIONS)

        filtered = filter_records(df, search_text, statuses)
        if filtered.empty:
            st.warning("No records match your search.")
        else:
            styler = filtered.style
            apply_fn = getattr(styler, "map", None) or styler.applymap
            st.dataframe(apply_fn(color_status, subset=["Status"]),
                         use_container_width=True, hide_index=True)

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
                st.rerun()
        except Exception:
            st.error("Could not read that file. Make sure it is a valid CSV.")

# ---------- ABOUT ----------
with tab_about:
    st.subheader("About This System")
    st.write("Tracks workshop tools, who borrowed them, and their condition.")
    st.markdown("**Developer:** Christian P. Carbo, Nathalie Grace Gilaga, Ivy Marie Bayarcal")
    st.caption("BES 212 - Computer Fundamentals and Programming")

st.markdown('<div class="footer">Built with Python and Streamlit</div>',
            unsafe_allow_html=True)