import streamlit as st
import requests
import pandas as pd
import os

BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")
API_URL = f"{BACKEND_URL}/api/employees/"

st.set_page_config(
    page_title="Employee Management System",
    page_icon="👥",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1a1a2e;
        text-align: center;
        padding: 1rem 0;
        border-bottom: 3px solid #e94560;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .success-msg { color: #28a745; font-weight: bold; }
    .error-msg   { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">👥 Employee Management System</div>', unsafe_allow_html=True)

# ── helpers ──────────────────────────────────────────────────────────────────

def get_employees(department=None):
    try:
        params = {}
        if department and department != "All":
            params['department'] = department
        r = requests.get(API_URL, params=params, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception as e:
        st.error(f"Backend connection error: {e}")
        return []

def add_employee(data):
    r = requests.post(API_URL, json=data, timeout=5)
    return r.status_code == 201, r.json()

def update_employee(emp_id, data):
    r = requests.put(f"{API_URL}{emp_id}/", json=data, timeout=5)
    return r.status_code == 200, r.json()

def delete_employee(emp_id):
    r = requests.delete(f"{API_URL}{emp_id}/", timeout=5)
    return r.status_code == 204

# ── sidebar nav ──────────────────────────────────────────────────────────────

st.sidebar.title("🗂️ Navigation")
page = st.sidebar.radio("Go to", ["📋 View Employees", "➕ Add Employee", "✏️ Update Employee", "❌ Delete Employee"])

DEPARTMENTS = ["Engineering", "Marketing", "HR", "Finance", "Sales", "Operations"]

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — VIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "📋 View Employees":
    st.subheader("📋 All Employees")

    col1, col2 = st.columns([3, 1])
    with col1:
        filter_dept = st.selectbox("Filter by Department", ["All"] + DEPARTMENTS)
    with col2:
        if st.button("🔄 Refresh"):
            st.rerun()

    employees = get_employees(filter_dept)

    if employees:
        # Summary metrics
        total   = len(employees)
        active  = sum(1 for e in employees if e['is_active'])
        avg_sal = sum(float(e['salary']) for e in employees) / total

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Employees", total)
        m2.metric("Active",          active)
        m3.metric("Inactive",        total - active)
        m4.metric("Avg Salary (₹)",  f"{avg_sal:,.0f}")

        # Table
        df = pd.DataFrame(employees)
        df['salary']    = df['salary'].apply(lambda x: f"₹{float(x):,.0f}")
        df['is_active'] = df['is_active'].apply(lambda x: "✅ Active" if x else "❌ Inactive")
        df.rename(columns={
            'id': 'ID', 'name': 'Name', 'email': 'Email',
            'department': 'Department', 'salary': 'Salary',
            'joining_date': 'Joining Date', 'is_active': 'Status'
        }, inplace=True)

        st.dataframe(df[['ID', 'Name', 'Email', 'Department', 'Salary', 'Joining Date', 'Status']],
                     use_container_width=True, hide_index=True)
    else:
        st.info("No employees found.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — ADD
# ══════════════════════════════════════════════════════════════════════════════
elif page == "➕ Add Employee":
    st.subheader("➕ Add New Employee")

    with st.form("add_form"):
        c1, c2 = st.columns(2)
        with c1:
            name       = st.text_input("Full Name *")
            department = st.selectbox("Department *", DEPARTMENTS)
        with c2:
            email  = st.text_input("Email *")
            salary = st.number_input("Salary (₹) *", min_value=10000, max_value=500000, value=50000, step=1000)

        submitted = st.form_submit_button("✅ Add Employee", use_container_width=True)

    if submitted:
        if not name or not email:
            st.error("Name and Email are required!")
        else:
            ok, resp = add_employee({"name": name, "email": email, "department": department, "salary": salary})
            if ok:
                st.success(f"✅ Employee **{name}** added successfully! ID: {resp['id']}")
                st.balloons()
            else:
                st.error(f"❌ Error: {resp}")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — UPDATE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "✏️ Update Employee":
    st.subheader("✏️ Update Employee")

    employees = get_employees()
    if not employees:
        st.warning("No employees available.")
    else:
        options = {f"{e['id']} — {e['name']} ({e['department']})": e for e in employees}
        selected_label = st.selectbox("Select Employee", list(options.keys()))
        emp = options[selected_label]

        with st.form("update_form"):
            c1, c2 = st.columns(2)
            with c1:
                name       = st.text_input("Full Name",   value=emp['name'])
                department = st.selectbox("Department",   DEPARTMENTS,
                                          index=DEPARTMENTS.index(emp['department']))
            with c2:
                email     = st.text_input("Email",        value=emp['email'])
                salary    = st.number_input("Salary (₹)", value=float(emp['salary']),
                                            min_value=10000.0, max_value=500000.0, step=1000.0)
                is_active = st.checkbox("Active", value=emp['is_active'])

            submitted = st.form_submit_button("💾 Save Changes", use_container_width=True)

        if submitted:
            ok, resp = update_employee(emp['id'], {
                "name": name, "email": email,
                "department": department, "salary": salary, "is_active": is_active
            })
            if ok:
                st.success(f"✅ Employee **{name}** updated successfully!")
            else:
                st.error(f"❌ Error: {resp}")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — DELETE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "❌ Delete Employee":
    st.subheader("❌ Delete Employee")

    employees = get_employees()
    if not employees:
        st.warning("No employees available.")
    else:
        options = {f"{e['id']} — {e['name']} ({e['department']})": e for e in employees}
        selected_label = st.selectbox("Select Employee to Delete", list(options.keys()))
        emp = options[selected_label]

        st.warning(f"⚠️ You are about to delete **{emp['name']}** from {emp['department']}. This cannot be undone!")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Confirm Delete", type="primary", use_container_width=True):
                if delete_employee(emp['id']):
                    st.success(f"✅ Employee **{emp['name']}** deleted.")
                    st.rerun()
                else:
                    st.error("❌ Delete failed.")
        with col2:
            if st.button("↩️ Cancel", use_container_width=True):
                st.info("Delete cancelled.")