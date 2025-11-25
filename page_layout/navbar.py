import streamlit as st
from pathlib import Path
from auth import auth  # Import authentication

def show_navbar(active_page):
    # Check if user is logged in
    user = st.session_state.get('user')
    
    # css file 
    css_path = Path("assets/style.css")
    if css_path.exists():
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.warning("style.css not found in assets/")

    # Define pages based on user role
    if user:
        user_role = user['role']
        if user_role == 'admin':
            pages = ["Home", "Cars","Staff", "Customers", "Sales", "Services", "Reports", "User Management"]
        elif user_role == 'editor':
            pages = ["Home", "Cars", "Customers",'staff', "Sales", "Services"]
        else: 
            pages = ["Home", "Cars", "Customers"]
    else:
        # Not logged in - show only Home
        pages = ["Home"]

    # create navbar using streamlit button
    st.markdown(f"""
    <div style='
        top: 80;
        left: 0;
        width: 100%;
        background-color: #1E1E1E;
        color: white;
        padding: 12px 30px;
        z-index: 1000;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
        display: flex;
        justify-content: space-between;
        align-items: center;
    '>
        <div style='display: flex; align-items: center; gap: 15px;'>
            <img src="https://media.istockphoto.com/id/1416937313/vector/car-sales-outline-icon-car-deal-with-hand-shake-line-vector-illustration.jpg?s=612x612&w=0&k=20&c=CnfVxpgkYVyAHUox3M1xi9PEX5xOCwx-u5xs75pgwfQ=" 
                 style="height: 50px; width: 50px; border-radius: 5px; object-fit: cover;"
                 alt="Car dealer logo Logo">
            <h3 style='margin: 0; color: #f9f9f9; font-size: 22px; font-weight: bold;'>Car Dealer Management System</h3>
        </div>
        <div style='display: flex; align-items: center; gap: 15px; color: #f9f9f9;'>
            {f"<span>👤 {user['full_name']} ({user['role'].title()})</span>" if user else "<span>Not logged in</span>"}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style='height: 5px; background: linear-gradient(90deg, #000000, #FF0000, #000000, #FF0000, #000000); margin: 1rem 0; border-radius: 3px;'></div>
    """, unsafe_allow_html=True) 
    
    # Create columns for navigation buttons + logout button
    num_columns = len(pages) + (1 if user else 0)  # Add extra column for logout if logged in
    cols = st.columns(num_columns)
    
    # Navigation buttons
    for i, page in enumerate(pages):
        with cols[i]:
            button_type = "primary" if active_page == page else "secondary"
            if st.button(page, use_container_width=True, type=button_type):
                # Check permission before navigating
                page_permission_map = {
                    "Home": "home",
                    "Cars": "cars", 
                    "Customers": "customers",
                    "Staff": "staff",
                    "Sales": "sales",
                    "Services": "services",
                    "Reports": "reports"
                }
                
                permission_required = page_permission_map.get(page, "home")
                if user and auth.has_permission(permission_required):
                    st.session_state.page = page
                    st.rerun()
                else:
                    st.error("Access denied!")
    
    # Logout button in last column if user is logged in
    if user:
        with cols[-1]:
            if st.button("🚪 Logout", use_container_width=True, type="secondary"):
                st.session_state.clear()
                st.rerun()