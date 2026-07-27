import pandas as pd
import streamlit as st
import mysql.connector
import time
import streamlit.components.v1 as components
from streamlit_js_eval import streamlit_js_eval


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="IT Training Institute",
    page_icon="🎓",
    layout="wide",
)


# ---------------- CROSS-TAB SYNC: Storage Event Listener ----------------
# When ANY tab changes 'logged_in' in localStorage, ALL other tabs
# automatically reload via the 'storage' event — achieving instant cross-tab logout/login

components.html("""
<script>
    window.addEventListener('storage', function(event) {
        if (event.key === 'logged_in') {
            window.parent.location.reload();
        }
    });
</script>
""", height=0)


# ---------------- SESSION STATE INIT ----------------

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if 'username' not in st.session_state:
    st.session_state.username = ""


# ---------------- SYNC SESSION FROM LOCALSTORAGE ----------------
# Reads localStorage on every load — handles new tab opening with same URL

ls_logged_in = streamlit_js_eval(
    js_expressions="localStorage.getItem('logged_in')",
    key="ls_read_login"
)

ls_username = streamlit_js_eval(
    js_expressions="localStorage.getItem('username')",
    key="ls_read_username"
)

# Only sync when JS has responded (ls_logged_in is not None = first render delay)
if ls_logged_in is not None:
    if ls_logged_in == "True" and ls_username:
        st.session_state.logged_in = True
        st.session_state.username = ls_username
    else:
        # localStorage was cleared (logout from another tab)
        st.session_state.logged_in = False
        st.session_state.username = ""


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="training_institude"
    )


# ---------------- CREATE USERS TABLE ----------------

def create_users_table():
    conn = get_connection()
    cursor = conn.cursor()
    query = """
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(255) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL
    )
    """
    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()


create_users_table()


# ---------------- REGISTER FUNCTION ----------------

def register_user(username, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users(username, password) VALUES (%s, %s)",
            (username, password)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True, "User registered successfully!"
    except mysql.connector.IntegrityError:
        return False, "Username already exists. Please choose another."
    except Exception as e:
        return False, f"Error: {str(e)}"


# ---------------- LOGIN FUNCTION ----------------

def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username = %s AND password = %s",
        (username, password)
    )
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result


# ---------------- GET ALL TABLE NAMES (EXCEPT users) ----------------

def get_all_tables():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'training_institude'
        AND table_name != 'users'
        ORDER BY table_name
    """)
    tables = [row[0] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return tables


# ---------------- GET DATA FROM A TABLE ----------------

def get_table_data(table_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM `{table_name}`")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    cursor.close()
    conn.close()
    return pd.DataFrame(rows, columns=columns)


# ---------------- SIDEBAR (only show when not logged in) ----------------

if not st.session_state.logged_in:
    menu = st.sidebar.selectbox("Select Option", ["Login", "Register"])
else:
    menu = "Dashboard"


# ================================================================
# ---------------- REGISTER PAGE ----------------
# ================================================================

if menu == "Register":

    st.title("📝 Student Registration")

    with st.form("register_form", clear_on_submit=True):

        new_user = st.text_input("Username")

        new_password = st.text_input("Password", type="password")

        register_button = st.form_submit_button("Register")

        if register_button:
            if not new_user or not new_password:
                st.warning("⚠️ Please enter both username and password.")
            else:
                success, msg = register_user(new_user, new_password)
                if success:
                    st.success(f"✅ {msg}")
                else:
                    st.error(f"❌ {msg}")


# ================================================================
# ---------------- LOGIN PAGE ----------------
# ================================================================

elif menu == "Login":

    st.title("🔐 Student Login")

    with st.form("login_form", clear_on_submit=True):

        username = st.text_input("Username")

        password = st.text_input("Password", type="password")

        login_button = st.form_submit_button("Login")

        if login_button:
            if not username or not password:
                st.warning("⚠️ Please enter username and password.")
            else:
                result = login_user(username, password)

                if result:

                    # Set Streamlit session state
                    st.session_state.logged_in = True
                    st.session_state.username = username

                    # ✅ Store ONLY username + logged_in in localStorage (NO password)
                    # This also triggers the 'storage' event in all other open tabs
                    streamlit_js_eval(
                        js_expressions=f"""
                        localStorage.setItem('username', '{username}');
                        localStorage.setItem('logged_in', 'True');
                        """,
                        key="set_login_storage"
                    )

                    st.success("✅ Logged in successfully!")
                    time.sleep(1)
                    st.rerun()

                else:
                    st.error("❌ Invalid username or password.")


# ================================================================
# ---------------- DASHBOARD (shown when logged in) ----------------
# ================================================================

if st.session_state.logged_in:

    st.title("🎓 IT Training Institute Dashboard")

    st.success(f"👋 Welcome, **{st.session_state.username}**!")

    st.divider()

    # ---- Show all tables ----
    st.subheader("📊 All Database Tables")

    tables = get_all_tables()

    if tables:
        for table in tables:
            with st.expander(f"📋 Table: `{table}`", expanded=True):
                df = get_table_data(table)
                if df.empty:
                    st.info(f"No records found in `{table}`.")
                else:
                    st.dataframe(df, use_container_width=True)
    else:
        st.info("No data tables found in the database (other than `users`).")

    st.divider()

    # ---- Logout Button ----
    if st.button("🚪 Logout", type="primary"):

        # Clear Streamlit session state
        st.session_state.logged_in = False
        st.session_state.username = ""

        # ✅ Clear localStorage — triggers 'storage' event → all other tabs reload instantly
        streamlit_js_eval(
            js_expressions="""
            localStorage.removeItem('username');
            localStorage.removeItem('logged_in');
            """,
            key="clear_login_storage"
        )

        st.success("✅ Logged out successfully.")
        time.sleep(1)
        st.rerun()