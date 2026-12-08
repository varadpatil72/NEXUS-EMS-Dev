import streamlit as st

from db import (
    add_employee,
    authenticate_user,
    delete_employee,
    get_all_employees,
    init_db,
    register_user,
    update_employee,
)

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Nexus EMS India | Workforce Portal",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS FOR ATTRACTIVE UI ---
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #64748B;
        margin-bottom: 2rem;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
    }
    div[data-testid="metric-container"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    </style>
""", unsafe_allow_html=True)

# --- DATABASE LAYER (see db.py) ---
init_db()

# --- SESSION STATE FOR LOGIN ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""


# --- LOGIN & REGISTER VIEW ---
def login_page():
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("<div class='main-header'>🏢 Nexus EMS</div>", unsafe_allow_html=True)
        st.markdown(
            "<div class='sub-header'>Sign in or register a new account to manage workforce records</div>",
            unsafe_allow_html=True,
        )

        tab_login, tab_register = st.tabs(["🔐 Login", "📝 Register New User"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submit = st.form_submit_button("Login", use_container_width=True, type="primary")

                if submit:
                    if authenticate_user(username, password):
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

            st.info("💡 **Demo Admin:** Username: `admin` | Password: `admin123`")

        with tab_register:
            with st.form("register_form", clear_on_submit=True):
                new_user = st.text_input("Choose Username*", placeholder="e.g., amit_hr")
                new_pass = st.text_input("Create Password*", type="password", placeholder="Minimum 4 characters")
                confirm_pass = st.text_input("Confirm Password*", type="password", placeholder="Re-enter password")
                reg_submit = st.form_submit_button("Create Account", use_container_width=True, type="primary")

                if reg_submit:
                    if not new_user or not new_pass:
                        st.warning("Please fill in both username and password.")
                    elif new_pass != confirm_pass:
                        st.error("Passwords do not match!")
                    elif len(new_pass) < 4:
                        st.warning("Password must be at least 4 characters long.")
                    else:
                        success, msg = register_user(new_user.strip(), new_pass)
                        if success:
                            st.success(msg)
                        else:
                            st.error(msg)


# --- MAIN DASHBOARD VIEW ---

def main_app():
    with st.sidebar:
        st.title("🏢 Nexus EMS")
        st.write(f"Welcome, **{st.session_state.username}**!")
        st.divider()
        menu = st.radio("Navigation", ["📊 Dashboard & Directory", "➕ Add Employee", "✏️ Update / Delete"])
        st.divider()
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    df = get_all_employees()

    # PAGE 1: DASHBOARD & VIEW
    if menu == "📊 Dashboard & Directory":
        st.markdown("<div class='main-header'>Workforce Overview</div>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        total_emp = len(df)
        total_payroll = df["salary"].sum() if not df.empty else 0
        avg_salary = df["salary"].mean() if not df.empty else 0

        col1.metric("Total Employees", f"{total_emp}")
        col2.metric("Total Monthly Payroll", f"₹{total_payroll:,.2f}")
        col3.metric("Average Salary", f"₹{avg_salary:,.2f}")

        st.divider()

        st.subheader("Employee Directory")
        search_query = st.text_input("🔍 Search by Name, ID, or Department", "")

        if not df.empty:
            if search_query:
                mask = df.apply(lambda row: row.astype(str).str.contains(search_query, case=False).any(), axis=1)
                filtered_df = df[mask]
            else:
                filtered_df = df

            display_df = filtered_df.copy()
            display_df["salary"] = display_df["salary"].apply(lambda x: f"₹{x:,.2f}")
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        else:
            st.warning("No employee records found. Go to 'Add Employee' to create records.")

    # PAGE 2: CREATE
    elif menu == "➕ Add Employee":
        st.markdown("<div class='main-header'>Onboard New Employee</div>", unsafe_allow_html=True)

        with st.form("add_emp_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                emp_id = st.text_input("Employee ID*", placeholder="e.g., EMP-101")
                name = st.text_input("Full Name*", placeholder="e.g., Priya Sharma")
                email = st.text_input("Email Address*", placeholder="priya.sharma@company.in")
            with col2:
                department = st.selectbox(
                    "Department", ["Engineering", "Human Resources", "Sales", "Marketing", "Finance"]
                )
                role = st.text_input("Job Role*", placeholder="e.g., Software Engineer")
                salary = st.number_input("Monthly Salary (₹)*", min_value=0.0, step=1000.0)
                join_date = st.date_input("Date of Joining")

            submitted = st.form_submit_button("Save Employee Record", type="primary")
            if submitted:
                if emp_id and name and email and role:
                    success, msg = add_employee(emp_id, name, email, department, role, salary, join_date)
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)
                else:
                    st.warning("Please fill out all required (*) fields.")

    # PAGE 3: UPDATE & DELETE
    elif menu == "✏️ Update / Delete":
        st.markdown("<div class='main-header'>Modify or Remove Records</div>", unsafe_allow_html=True)

        if df.empty:
            st.warning("No employees available to edit.")
        else:
            emp_list = df["emp_id"].tolist()
            selected_id = st.selectbox("Select Employee ID", emp_list)
            matched_rows = df[df["emp_id"] == selected_id]
            emp_data = matched_rows.iloc[0]

            st.info(f"Editing record for: **{emp_data['name']}** ({emp_data['email']})")

            tab1, tab2 = st.tabs(["Update Details", "Delete Record"])

            with tab1:
                with st.form("update_form"):
                    depts = ["Engineering", "Human Resources", "Sales", "Marketing", "Finance"]
                    current_dept_idx = depts.index(emp_data["department"]) if emp_data["department"] in depts else 0

                    new_dept = st.selectbox("Department", depts, index=current_dept_idx)
                    new_role = st.text_input("Job Role", value=emp_data["role"])
                    new_salary = st.number_input("Monthly Salary (₹)", value=float(emp_data["salary"]), step=1000.0)

                    if st.form_submit_button("Update Employee", type="primary"):
                        update_employee(selected_id, new_dept, new_role, new_salary)
                        st.success("Record updated! Refreshing...")
                        st.rerun()

            with tab2:
                st.warning("⚠️ This action is permanent and cannot be undone.")
                if st.button("Permanently Delete Employee", type="primary"):
                    delete_employee(selected_id)
                    st.success("Employee deleted.")
                    st.rerun()


# --- APP ROUTER ---
if st.session_state.logged_in:
    main_app()
else:
    login_page()
