import streamlit as st
from pathlib import Path
from page_layout.home import show_home
from page_layout.cars import show_cars
from page_layout.customers import show_customers
from page_layout.sales import show_sales
from page_layout.services import show_services
from page_layout.report import show_reports
from page_layout.navbar import show_navbar
from page_layout.footer import show_footer  
from page_layout.staffs import show_staff
from auth import auth 

def load_css(css_file):
    """Load CSS from file"""
    css_path = Path(css_file)
    if css_path.exists():
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.warning(f"{css_file} not found")

def login_page():
    """Login page with attractive styling"""
    st.set_page_config(
        page_title="DriveSmart Motors - Login", 
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    load_css("assets/style.css")
    
    # Main container
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div class="login-container pulse-animation">
            <div class="login-header">
                <img src="https://media.istockphoto.com/id/1416937313/vector/car-sales-outline-icon-car-deal-with-hand-shake-line-vector-illustration.jpg?s=612x612&w=0&k=20&c=CnfVxpgkYVyAHUox3M1xi9PEX5xOCwx-u5xs75pgwfQ=" 
                     class="login-logo"
                     alt="Car Dealer Logo">
                <div class="login-title">Car Dealer Management System</div>
                <div class="login-subtitle">Premium Automotive Management System</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Login form inside the container
        with st.container():
            
            with st.form("login_form"):
                st.markdown('<div style="color: white; font-size: 1.3rem; margin-bottom: 1.5rem; text-align: center;">User Login</div>', unsafe_allow_html=True)
                
                # Add CSS classes to inputs
                st.markdown('<div class="login-input">', unsafe_allow_html=True)
                username = st.text_input(
                    "**👤 Username**", 
                    placeholder="Enter your username",
                    key="username_input"
                )
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown('<div class="login-input">', unsafe_allow_html=True)
                password = st.text_input(
                    "**🔒 Password**", 
                    type="password", 
                    placeholder="Enter your password",
                    key="password_input"
                )
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown('<div class="login-button">', unsafe_allow_html=True)
                submit = st.form_submit_button(
                    "**Submit**", 
                    use_container_width=True
                )
                st.markdown('</div>', unsafe_allow_html=True)
                
                if submit:
                    if username and password:
                        user = auth.authenticate(username, password)
                        if user:
                            st.session_state.user = user
                            st.session_state.logged_in = True
                            st.session_state.page = "Home"
                            st.success(f"🎉 Welcome back, {user['full_name']}!")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("❌ Invalid username or password")
                    else:
                        st.warning("⚠️ Please enter both username and password")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Footer note
        st.markdown("""
        <div class="login-page-footer">
            🔒 Car Dealer Management System
        </div>
        """, unsafe_allow_html=True)

def show_user_management_page():
    st.title("👤 User Management")
    st.markdown("---")
    st.info("User management system (Admin only)")
    
    tab1, tab2 = st.tabs(["View Users", "Add New User"])
    
    with tab1:
        st.subheader("Current Users")
        users = auth.get_all_users()
        if users:
            for user in users:
                user_id, username, role, full_name, email, is_active = user
                
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.write(f"**{full_name}**")
                    st.write(f"👤 @{username} | 📧 {email}")
                
                with col2:
                    role_color = {
                        'admin': '🔴',
                        'editor': '🟡', 
                        'staff': '🟢'
                    }
                    status = "🟢 Active" if is_active else "🔴 Inactive"
                    st.write(f"{role_color.get(role, '⚪')} {role.title()}")
                    st.write(f"{status}")
                
                with col3:
                    if user_id != st.session_state.user['id']:  # Can't deactivate yourself
                        new_status = not is_active
                        button_text = "🟢 Activate" if not is_active else "🔴 Deactivate"
                        if st.button(button_text, key=f"toggle_{user_id}"):
                            if auth.update_user_status(user_id, new_status):
                                st.success(f"User {'activated' if new_status else 'deactivated'}!")
                                st.rerun()
                
                st.markdown("---")
        else:
            st.info("No users found in the database")
    
    with tab2:
        st.subheader("Create New User")
        with st.form("create_user_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                new_username = st.text_input("👤 Username", placeholder="Enter username")
                new_password = st.text_input("🔒 Password", type="password", placeholder="Enter password")
                new_role = st.selectbox("🎭 Role", ["admin", "editor", "staff"])
            
            with col2:
                new_fullname = st.text_input("📛 Full Name", placeholder="Enter full name")
                new_email = st.text_input("📧 Email", placeholder="Enter email address")
            
            st.markdown("---")
            
            if st.form_submit_button("➕ Create User", use_container_width=True):
                if new_username and new_password and new_fullname:
                    if auth.create_user(new_username, new_password, new_role, new_fullname, new_email):
                        st.success(f"✅ User '{new_username}' created successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Username already exists or database error")
                else:
                    st.warning("⚠️ Please fill in all required fields (Username, Password, Full Name)")

def main_app():
    """Main application after login"""
    st.set_page_config(
        page_title="Car Dealer Management System", 
        layout="wide",
        initial_sidebar_state="collapsed"
    )

    load_css("assets/style.css")

    # Initialize session state for page navigation
    if "page" not in st.session_state:
        st.session_state.page = "Home"

    # Get current user
    user = st.session_state.user
    
    # Check if user has permission for current page
    page_permission_map = {
        "Home": "home",
        "Cars": "cars", 
        "Customers": "customers",
        "Staff": "staff",
        "Sales": "sales",
        "Services": "services",
        "Reports": "reports"
    }
    
    current_page_permission = page_permission_map.get(st.session_state.page, "home")
    
    if not auth.has_permission(current_page_permission):
        st.error("🚫 Access Denied - You don't have permission to access this page")
        st.info(f"Please contact administrator for access to {st.session_state.page} page")
        
        # Redirect to home if no permission
        st.session_state.page = "Home"
        st.rerun()
        return

    # Show navbar (pass current active page)
    show_navbar(st.session_state.page)

    # Display the appropriate page based on session state
    page = st.session_state.page

    if page == "Home":
        show_home()
    elif page == "Cars":
        show_cars()
    elif page == "Customers":
        show_customers()
    elif page == "Staff": 
        show_staff()
    elif page == "Sales":
        show_sales()
    elif page == "Services":
        show_services()
    elif page == "Reports":
        show_reports()
    elif page == "User Management":
        show_user_management_page()
    else:
        st.error("Page not found!")

    # Footer
    show_footer()

def main():
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    # Check if user is logged in
    if not st.session_state.logged_in:
        login_page()
    else:
        main_app()

if __name__ == "__main__":
    main()