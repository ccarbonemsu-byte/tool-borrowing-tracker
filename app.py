import base64
import html
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

# ---------- CONFIG ----------
st.set_page_config(page_title="Tool Borrowing Tracker", page_icon="🔧", layout="wide")

LOGO_PATH = Path(__file__).parent / "logo.jpg"
DATA_FILE = Path(__file__).parent / "tool_records.csv"
COLUMNS = ["Tool ID", "Tool Name", "Status", "Borrower", "Quantity", "Date"]
STATUS_OPTIONS = ["Available", "Borrowed", "Damaged"]
MENU = ["Dashboard", "Data Entry", "Records", "About"]
USERS = {"admin": "admin123", "staff": "staff123"}
CHART_COLORS = {"Available": "#2E8B6A", "Borrowed": "#E08A3C", "Damaged": "#B3261E"}
PILL_COLORS = {"Available": "#1F6B4F", "Borrowed": "#B45309", "Damaged": "#B3261E"}

# ---------- STYLE (Forest and Cream) ----------
MAIN_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Fraunces:wght@600&display=swap');

html, body, .stMarkdown, button, input, label, p, span, div {
    font-family: 'DM Sans', sans-serif;
}
h1, h1 *, h2, h2 *, h3, h3 *,
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
    font-family: 'Fraunces', serif !important; font-weight: 600;
}
h1, h2, h3 { color: #1F3D36; letter-spacing: -0.5px; }
h1 { font-size: 2.5rem !important; line-height: 1.15; }
[data-testid="stSidebar"] h2 { font-size: 1.5rem !important; }
[data-testid="stIconMaterial"], .material-symbols-rounded {
    font-family: 'Material Symbols Rounded' !important;
}
.stApp { background: #F4EFE6; color: #1F3D36; }
[data-testid="stHeader"] { background: transparent; }

/* Sidebar */
[data-testid="stSidebar"] { background: #1F3D36; }
[data-testid="stSidebar"] * { color: #F4EFE6; }
[data-testid="stSidebar"] h2 { color: #F4EFE6; }
[data-testid="stSidebar"] hr { border-color: rgba(244,239,230,0.25); }
[data-testid="stSidebar"] .stButton > button {
    background: #E08A3C; color: #1F3D36; border: none; border-radius: 12px;
    font-weight: 600; width: 100%;
}
[data-testid="stSidebar"] .stButton > button p { color: #1F3D36; }

/* Metric cards */
[data-testid="stMetric"] {
    background: #FFFFFF; border-radius: 18px; padding: 16px 20px;
    box-shadow: 0 4px 14px rgba(31,61,54,0.10);
}
[data-testid="stMetric"]::after {
    content: ""; display: block; width: 36px; height: 4px; border-radius: 4px;
    margin-top: 6px; background: #1F3D36;
}
[data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"]::after,
[data-testid="column"]:nth-child(2) [data-testid="stMetric"]::after { background: #2E8B6A; }
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"]::after,
[data-testid="column"]:nth-child(3) [data-testid="stMetric"]::after { background: #E08A3C; }
[data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"]::after,
[data-testid="column"]:nth-child(4) [data-testid="stMetric"]::after { background: #B3261E; }
[data-testid="stMetricLabel"] p { color: #5b6b64; font-size: 0.85rem; }
[data-testid="stMetricValue"] { font-family: 'Fraunces', serif; font-size: 2.4rem; color: #1F3D36; }

/* White cards (st.container with border) */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF; border: none; border-radius: 18px;
    box-shadow: 0 4px 14px rgba(31,61,54,0.10); padding: 8px 12px;
}
.card-title { font-weight: 600; font-size: 1.05rem; color: #1F3D36; margin-bottom: 8px; }
.rt { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
.rt th { color: #5b6b64; font-weight: 400; text-align: left; padding: 8px 0; border-bottom: 1px solid #eadfcd; }
.rt td { padding: 10px 0; border-bottom: 1px solid #eadfcd; color: #1F3D36; }
.pill { color: #FFFFFF; border-radius: 999px; padding: 3px 12px; font-weight: 600; font-size: 0.8rem; }

/* Forms and buttons */
[data-testid="stForm"] {
    background: #FFFFFF; border: none; border-radius: 18px; padding: 22px;
    box-shadow: 0 4px 14px rgba(31,61,54,0.10);
}
.stButton > button, .stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: #1F3D36; color: #F4EFE6; border: none; border-radius: 999px;
    padding: 8px 26px; font-weight: 600;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: #E08A3C; color: #1F3D36;
}
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
    background: #E08A3C; color: #1F3D36;
}
.stButton:has(button[kind="primary"]), .stButton:has([data-testid="stBaseButton-primary"]) {
    display: flex; justify-content: flex-end;
}
.hero-sub { color: #5b6b64; margin-top: -10px; margin-bottom: 18px; }
.footer { text-align: center; color: #5b6b64; font-size: 0.8rem; margin-top: 30px; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 4px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    width: 100%; padding: 11px 14px; border-radius: 12px; cursor: pointer;
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(244,239,230,0.08); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: rgba(244,239,230,0.16); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { font-weight: 600; }
</style>
"""

LOGIN_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Fraunces:wght@600&display=swap');
html, body, .stMarkdown, button, input, label, p, span, div { font-family: 'DM Sans', sans-serif; }
.stApp { background: #F4EFE6; }
[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stHeader"] { display: none; }
.block-container { padding-top: 1.5rem; max-width: 1200px; }
.topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 26px; }
.brand { display: flex; align-items: center; gap: 14px; }
.brand-name { font-family: 'Fraunces', serif; font-size: 1.5rem; color: #1F3D36; }
.pill { padding: 8px 20px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
        letter-spacing: 1px; color: #F4EFE6; background: #1F3D36; }
.login-title { font-family: 'Fraunces', serif; font-size: 2rem; line-height: 1.15;
               color: #1F3D36; margin: 0 0 8px 0; }
.login-sub { color: #5b6b64; font-size: 0.95rem; margin-bottom: 14px; }
[data-testid="stForm"] {
    background: #FFFFFF; border: none; border-top: 6px solid #E08A3C; border-radius: 24px;
    padding: 32px; box-shadow: 0 16px 40px rgba(31,61,54,0.18);
}
[data-testid="stForm"] label p { color: #1F3D36; font-weight: 600; }
[data-testid="stFormSubmitButton"] > button {
    width: 100%; padding: 12px 0; background: #1F3D36; color: #F4EFE6;
    border: none; border-radius: 999px; font-weight: 600;
}
[data-testid="stFormSubmitButton"] > button:hover { background: #E08A3C; color: #1F3D36; }
.side-panel { background: #1F3D36; color: #F4EFE6; border-radius: 24px; padding: 40px;
              min-height: 380px; display: flex; flex-direction: column; justify-content: center; }
.side-panel h2 { font-family: 'Fraunces', serif; color: #F4EFE6; font-size: 2.2rem; margin: 0 0 12px 0; }
.side-panel p { color: #cfdcd5; font-size: 1rem; margin: 0; }
</style>
"""


# ---------- FUNCTIONS ----------
def logo_html(size=56):
    """Return the logo as an HTML image, or a 'TT' badge if logo.jpg is missing or invalid."""
    try:
        data = LOGO_PATH.read_bytes()
        if data[:2] == b"\xff\xd8":  # real JPEG files start with these two bytes
            encoded = base64.b64encode(data).decode()
            return ('<img src="data:image/jpeg;base64,' + encoded + '" style="width:'
                    + str(size) + 'px;height:' + str(size)
                    + 'px;border-radius:50%;border:3px solid #E08A3C;background:#fff;">')
    except OSError:
        pass
    return ('<div style="width:' + str(size) + 'px;height:' + str(size)
            + 'px;border-radius:50%;background:#E08A3C;color:#1F3D36;display:flex;'
            'align-items:center;justify-content:center;font-weight:700;">TT</div>')


def check_login(username, password):
    """Return True if the username exists and the password matches."""
    return USERS.get(username.strip()) == password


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
    """Create the next ID (T-001, T-002...) from the highest number already used."""
    numbers = []
    for rec in records:
        try:
            numbers.append(int(str(rec["Tool ID"]).split("-")[1]))
        except (ValueError, IndexError):
            pass
    next_number = max(numbers) + 1 if numbers else 1
    return "T-" + str(next_number).zfill(3)


def count_by_status(records):
    """Loop through the records and total the quantity for each status."""
    counts = {"Available": 0, "Borrowed": 0, "Damaged": 0}
    for rec in records:
        if rec["Status"] in counts:
            counts[rec["Status"]] += int(rec["Quantity"])
    return counts


def filter_records(df, search_text, statuses):
    """Filter the table by search text (tool or borrower) and by status."""
    if search_text.strip():
        mask = (
            df["Tool Name"].str.contains(search_text, case=False, na=False, regex=False)
            | df["Borrower"].str.contains(search_text, case=False, na=False, regex=False)
        )
        df = df[mask]
    if statuses:
        df = df[df["Status"].isin(statuses)]
    return df


def color_status(value):
    """Return a CSS style for a Status cell."""
    if value == "Available":
        return "background-color: #1F6B4F; color: white; font-weight: 600"
    elif value == "Borrowed":
        return "background-color: #B45309; color: white; font-weight: 600"
    elif value == "Damaged":
        return "background-color: #B3261E; color: white; font-weight: 600"
    return ""


def styled_table(df):
    """Apply status colors to a DataFrame (works on old and new pandas)."""
    styler = df.style
    apply_fn = getattr(styler, "map", None) or styler.applymap
    return apply_fn(color_status, subset=["Status"])


def supabase_ready():
    """Return True if the database address and key are set in Streamlit secrets."""
    try:
        return "SUPABASE_URL" in st.secrets and "SUPABASE_KEY" in st.secrets
    except Exception:
        return False


def db_headers():
    """Headers needed to talk to the Supabase database."""
    key = st.secrets["SUPABASE_KEY"]
    headers = {"apikey": key, "Content-Type": "application/json"}
    if key.startswith("eyJ"):
        headers["Authorization"] = "Bearer " + key
    return headers


def db_url():
    """Web address of the tool_records table."""
    return st.secrets["SUPABASE_URL"].rstrip("/") + "/rest/v1/tool_records"


def load_from_csv():
    """Read records from the local backup file tool_records.csv."""
    try:
        df = pd.read_csv(DATA_FILE)
        if list(df.columns) == COLUMNS:
            df = df.fillna("-")
            df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0).astype(int)
            return df.to_dict("records")
    except (OSError, ValueError):
        pass
    return []


def load_records():
    """Load records from the online database, or from the CSV backup if it is unavailable."""
    if supabase_ready():
        try:
            resp = requests.get(db_url() + "?select=*&order=tool_id", headers=db_headers(), timeout=10)
            resp.raise_for_status()
            records = []
            for row in resp.json():
                records.append({
                    "Tool ID": row["tool_id"],
                    "Tool Name": row["tool_name"],
                    "Status": row["status"],
                    "Borrower": row["borrower"],
                    "Quantity": int(row["quantity"]),
                    "Date": row["date_added"],
                })
            return records
        except (requests.RequestException, KeyError, ValueError):
            st.warning("Could not reach the online database. Showing the local backup instead.")
    return load_from_csv()


def save_records():
    """Save the current records to the online database and to the local CSV backup."""
    records = st.session_state.records
    try:
        pd.DataFrame(records, columns=COLUMNS).to_csv(DATA_FILE, index=False)
    except OSError:
        pass
    if supabase_ready():
        rows = []
        for rec in records:
            rows.append({
                "tool_id": str(rec["Tool ID"]),
                "tool_name": str(rec["Tool Name"]),
                "status": str(rec["Status"]),
                "borrower": str(rec["Borrower"]),
                "quantity": int(rec["Quantity"]),
                "date_added": str(rec["Date"]),
            })
        try:
            headers = db_headers()
            requests.delete(db_url() + "?tool_id=not.is.null", headers=headers, timeout=10).raise_for_status()
            if rows:
                headers["Prefer"] = "return=minimal"
                requests.post(db_url(), headers=headers, json=rows, timeout=10).raise_for_status()
        except requests.RequestException:
            st.error("Could not save to the online database. Download a CSV backup to be safe.")


def recent_table_html(records):
    """Build an HTML table of the 5 newest records with colored status pills."""
    rows = ""
    for rec in records[-5:]:
        status = rec["Status"]
        pill = ('<span class="pill" style="background:' + PILL_COLORS.get(status, "#5b6b64")
                + '">' + html.escape(str(status)) + '</span>')
        rows += ("<tr><td>" + html.escape(str(rec["Tool Name"])) + "</td><td>"
                 + html.escape(str(rec["Borrower"])) + "</td><td>" + pill + "</td></tr>")
    return ('<table class="rt"><tr><th>Tool</th><th>Borrower</th><th>Status</th></tr>'
            + rows + "</table>")


def go_to_entry():
    """Button callback: jump to the Data Entry page."""
    st.session_state.page = "Data Entry"


def load_sample_data():
    """Fill the records with demo data for presentations."""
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
    save_records()


# ---------- SESSION STATE ----------
if "records" not in st.session_state:
    st.session_state.records = load_records()
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = ""


# ---------- LOGIN PAGE ----------
def show_login_page():
    """Draw the login screen and handle the Login button."""
    st.markdown(LOGIN_STYLE, unsafe_allow_html=True)
    st.markdown(
        '<div class="topbar"><div class="brand">' + logo_html(60)
        + '<span class="brand-name">Workshop Tool Borrowing Tracker</span></div>'
        '<span class="pill">SECURE PORTAL</span></div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns([1.1, 1])
    with left:
        with st.form("login_form"):
            st.markdown(
                '<p class="login-title">Tool Borrowing<br>Tracking System</p>'
                '<p class="login-sub">Sign in to manage workshop tools, borrowers, '
                'and equipment status.</p>',
                unsafe_allow_html=True,
            )
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password",
                                     placeholder="Enter your password")
            login_clicked = st.form_submit_button("Login")
        if login_clicked:
            if not username.strip() or not password:
                st.warning("Please enter both username and password.")
            elif check_login(username, password):
                st.session_state.logged_in = True
                st.session_state.user = username.strip()
                st.rerun()
            else:
                st.error("Incorrect username or password.")
        st.caption("Demo accounts: admin / admin123 or staff / staff123")
    with right:
        st.markdown(
            '<div class="side-panel"><h2>Know every tool.</h2>'
            '<p>See who has which tool, what is available, and what needs repair.</p></div>',
            unsafe_allow_html=True,
        )


if not st.session_state.logged_in:
    show_login_page()
    st.stop()

st.markdown(MAIN_STYLE, unsafe_allow_html=True)


# ---------- PAGES ----------
def render_dashboard():
    """Show summary metrics, a colored chart, and the most recent records."""
    records = st.session_state.records
    counts = count_by_status(records)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total records", len(records))
    m2.metric("Available", counts["Available"])
    m3.metric("Borrowed", counts["Borrowed"])
    m4.metric("Damaged", counts["Damaged"])
    st.write("")

    if not records:
        st.info("No records yet. Add tools in Data Entry, or click Load sample data in the sidebar.")
        return

    left, right = st.columns([1, 1.3])
    with left:
        with st.container(border=True):
            st.markdown('<div class="card-title">Tools by status</div>', unsafe_allow_html=True)
            chart_df = pd.DataFrame({
                "Status": list(counts.keys()),
                "Quantity": list(counts.values()),
                "Color": [CHART_COLORS[s] for s in counts],
            })
            chart_spec = {
                "width": "container",
                "height": 320,
                "config": {"view": {"stroke": None}},
                "mark": {"type": "bar", "cornerRadiusTopLeft": 10, "cornerRadiusTopRight": 10},
                "encoding": {
                    "x": {
                        "field": "Status", "type": "nominal", "sort": STATUS_OPTIONS,
                        "scale": {"paddingInner": 0.35, "paddingOuter": 0.2},
                        "axis": {"title": None, "labelAngle": 0, "labelFontSize": 12,
                                 "labelColor": "#1F3D36", "grid": False,
                                 "ticks": False, "domain": False},
                    },
                    "y": {"field": "Quantity", "type": "quantitative", "axis": None},
                    "color": {
                        "field": "Status", "type": "nominal", "legend": None,
                        "scale": {"domain": list(CHART_COLORS.keys()),
                                  "range": list(CHART_COLORS.values())},
                    },
                    "tooltip": [{"field": "Status", "type": "nominal"},
                                {"field": "Quantity", "type": "quantitative"}],
                },
            }
            try:
                st.vega_lite_chart(chart_df, chart_spec)
            except Exception:
                st.bar_chart(chart_df.set_index("Status")[["Quantity"]], color="#2E8B6A")
    with right:
        with st.container(border=True):
            st.markdown('<div class="card-title">Recent records</div>', unsafe_allow_html=True)
            st.markdown(recent_table_html(records), unsafe_allow_html=True)


def render_entry():
    """Form to add a tool, and a section to return borrowed tools."""
    st.subheader("Add a tool record")
    with st.form("entry_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        tool_name = c1.text_input("Tool / instrument name")
        status = c2.selectbox("Status", STATUS_OPTIONS)
        c3, c4 = st.columns(2)
        borrower = c3.text_input("Borrower name (required if Borrowed)")
        quantity = c4.number_input("Quantity (pcs)", min_value=0, value=1, step=1)
        submitted = st.form_submit_button("Add record")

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
            save_records()
            st.success(tool_name.strip() + " added successfully!")

    st.divider()
    st.subheader("Return a tool")
    borrowed_ids = [r["Tool ID"] for r in st.session_state.records
                    if r["Status"] == "Borrowed"]
    if not borrowed_ids:
        st.info("No borrowed tools to return.")
    else:
        chosen = st.selectbox("Select Tool ID to return", borrowed_ids)
        if st.button("Mark as returned"):
            for rec in st.session_state.records:
                if rec["Tool ID"] == chosen:
                    rec["Status"] = "Available"
                    rec["Borrower"] = "-"
            save_records()
            st.rerun()


def render_records():
    """Searchable table, CSV download, and optional CSV upload."""
    st.subheader("All records")
    if not st.session_state.records:
        st.info("No records yet. Add one in Data Entry.")
    else:
        df = pd.DataFrame(st.session_state.records, columns=COLUMNS)
        col1, col2 = st.columns(2)
        search_text = col1.text_input("Search by tool or borrower")
        statuses = col2.multiselect("Filter by status", STATUS_OPTIONS)

        filtered = filter_records(df, search_text, statuses)
        if filtered.empty:
            st.warning("No records match your search.")
        else:
            st.dataframe(styled_table(filtered), hide_index=True)

        st.download_button(
            "Download CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="tool_records.csv",
            mime="text/csv",
        )

    st.divider()
    st.subheader("Reload saved records (optional)")
    uploaded = st.file_uploader("Upload a CSV exported earlier", type="csv")
    if uploaded is not None:
        try:
            new_df = pd.read_csv(uploaded)
            if list(new_df.columns) != COLUMNS:
                st.error("CSV columns do not match the expected format.")
            elif st.button("Load these records"):
                new_df = new_df.fillna("-")
                new_df["Quantity"] = pd.to_numeric(new_df["Quantity"], errors="coerce").fillna(0).astype(int)
                st.session_state.records = new_df.to_dict("records")
                save_records()
                st.rerun()
        except Exception:
            st.error("Could not read that file. Make sure it is a valid CSV.")


def render_about():
    """Describe the system and its developers."""
    st.subheader("About this system")
    st.write("Tracks workshop tools, who borrowed them, and their condition.")
    st.markdown("**Developers:** Christian P. Carbo, Nathalie Grace Gilaga, Ivy Marie Bayarcal")
    st.caption("BES 212 - Computer Fundamentals and Programming")


# ---------- SIDEBAR ----------
st.sidebar.markdown(logo_html(64), unsafe_allow_html=True)
st.sidebar.markdown("## Tool Tracker")
st.sidebar.caption("BES 212 Final Project")
page = st.sidebar.radio("Menu", MENU, key="page", label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.write("Signed in as **" + st.session_state.user + "**")
if st.sidebar.button("Load sample data"):
    load_sample_data()
    st.rerun()
if st.sidebar.button("Clear all records"):
    st.session_state.records = []
    save_records()
    st.rerun()
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.user = ""
    st.rerun()

# ---------- MAIN AREA ----------
if page == "Dashboard":
    head_left, head_right = st.columns([4, 1])
    with head_left:
        st.title("Good day, " + st.session_state.user)
        st.markdown('<p class="hero-sub">Who has which tool, what is free, and what needs repair.</p>',
                    unsafe_allow_html=True)
    head_right.button("+ Add tool", type="primary", on_click=go_to_entry)
else:
    st.title("Workshop Tool Borrowing Tracker")
    st.markdown('<p class="hero-sub">Know who has which tool, what is free, and what needs repair.</p>',
                unsafe_allow_html=True)

if page == "Dashboard":
    render_dashboard()
elif page == "Data Entry":
    render_entry()
elif page == "Records":
    render_records()
else:
    render_about()

st.markdown('<div class="footer">Built with Python and Streamlit</div>', unsafe_allow_html=True)