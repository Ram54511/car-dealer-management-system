# page_layout/staff.py
import streamlit as st
import pandas as pd
from get_connection import get_connection
from auth import auth

def show_staff():
    # Permission check - only admin and editor can access
    if not auth.has_permission('staff'):
        st.error("🚫 Access Denied - You don't have permission to access the Staff page")
        st.info("Please contact administrator for access")
        return
    
    st.title("Staff Management")
    st.markdown("---")
    
    # Display staff records
    display_conn = get_connection()
    if display_conn:
        try:
            query = """
            SELECT 
                staff_id,
                firstname,
                lastname,
                jobtitle,
                phone,
                email
            FROM drivesmart.staff
            ORDER BY staff_id
            """
            
            df = pd.read_sql(query, display_conn)
            
            if not df.empty:
                # Download button
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.info(f"**📊 Total Staff Members: {len(df)}**")
                with col2:
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name="staff_records.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                
                # Custom CSS for beautiful table
                st.markdown("""
                <style>
                .staff-table {
                    border-collapse: collapse;
                    width: 100%;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    margin: 20px 0;
                }
                .staff-table th {
                    background-color: #1E1E1E;
                    color: white;
                    padding: 12px 15px;
                    text-align: left;
                    font-weight: bold;
                    border: none;
                }
                .staff-table td {
                    padding: 12px 15px;
                    border-bottom: 1px solid #ddd;
                }
                .staff-table tr:nth-child(even) {
                    background-color: #f8f9fa;
                }
                .staff-table tr:hover {
                    background-color: #e3f2fd;
                    transition: background-color 0.3s ease;
                }
                .linked-account {
                    color: #28a745;
                    font-weight: bold;
                }
                .not-linked {
                    color: #dc3545;
                    font-weight: bold;
                }
                </style>
                """, unsafe_allow_html=True)
                
                # Display data as HTML table
                html_table = df.to_html(
                    index=False, 
                    classes='staff-table',
                    escape=False,
                    formatters={
                        'account_status': lambda x: f'<span class="{"linked-account" if "Linked" in x else "not-linked"}">{x}</span>'
                    }
                )
                st.markdown(html_table, unsafe_allow_html=True)
                
            else:
                st.info("📭 No staff members found in the database.")

        except Exception as e:
            st.error(f"❌ Error fetching staff data: {e}")
        finally:
            display_conn.close()
    else:
        st.error("🚫 Database connection failed.")
    
    # Add new staff form (only for admin and editor)
    if st.session_state.user['role'] in ['admin', 'editor']:
        st.markdown("---")
        st.subheader("➕ Add New Staff Member")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                first_name = st.text_input("**First Name**", placeholder="e.g., John", key="staff_first_name")
                last_name = st.text_input("**Last Name**", placeholder="e.g., Doe", key="staff_last_name")
                jobtitle = st.text_input("**jobtitle**", placeholder="e.g., Sales Manager", key="staff_position")
                
            with col2:
                phone = st.text_input("**Phone**", placeholder="e.g., +1-234-567-8900", key="staff_phone")
                email = st.text_input("**Email**", placeholder="e.g., john.doe@drivesmart.com", key="staff_email")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("**Add Staff Member**", type="primary", use_container_width=True, key="add_staff"):
                    if first_name and last_name and jobtitle:
                        try:
                            conn = get_connection()
                            if conn:
                                cursor = conn.cursor()
                                    
                                # Execute insert query
                                cursor.execute("""
                                    INSERT INTO drivesmart.Staff 
                                    (firstname, lastname, jobtitle,phone, email)
                                    VALUES (%s, %s, %s, %s, %s)
                                """, (first_name, last_name, jobtitle, phone, email))
                                
                                # Commit the transaction
                                conn.commit()
                                
                                st.success(f"✅ Staff member {first_name} {last_name} added successfully!")
                                st.info(f"""
                                **Staff Details Saved:**
                                - Name: {first_name} {last_name}
                                - Position: {jobtitle}
                                - Phone: {phone}
                                - Email: {email}
                                """)
                                
                                # Refresh page
                                st.rerun()
                            else:
                                st.error("❌ Database connection failed. Could not save staff member.")
                                
                        except Exception as e:
                            st.error(f"❌ Error saving staff to database: {e}")
                            
                    else:
                        st.warning("⚠️ Please fill in all required fields (First Name, Last Name, Position)")