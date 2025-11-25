import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from get_connection import get_connection
from queries import GET_ALL_SERVICES, GET_ALL_CARS_FOR_SERVICES, GET_ALL_STAFF_FOR_DROPDOWN, INSERT_SERVICE, GET_SERVICES_BY_INTERVAL
from auth import auth

def show_services():
    # permission check 
    if not auth.has_permission('cars'):
        st.error("🚫 Access Denied - You don't have permission to access the Cars page")
        st.info("Please contact administrator for access")
        return
    # Title and buttons in the same row
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        st.title("Service Records")
    
    # Initialize session state for interval search
    if 'show_interval_search' not in st.session_state:
        st.session_state.show_interval_search = False
    if 'days_before' not in st.session_state:
        st.session_state.days_before = 60
    if 'days_after' not in st.session_state:
        st.session_state.days_after = 30
    
    # Display services records section
    display_conn = get_connection()
    if display_conn:
        try:
            # Interval Search button
            with col2:
                search_text = "📋 Show All" if st.session_state.show_interval_search else "📅 Interval Search"
                if st.button(search_text, use_container_width=True, 
                           help="Toggle between all services and interval search"):
                    st.session_state.show_interval_search = not st.session_state.show_interval_search
                    st.session_state.current_page_services = 1  # Reset to first page
                    st.rerun()
            
            # Interval search controls
            if st.session_state.show_interval_search:
                st.subheader("🔍 Search Services by Date Interval")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    days_before = st.number_input(
                        "**Days Before Today**",
                        min_value=0,
                        max_value=365,
                        value=st.session_state.days_before,
                        help="Number of days to look back from today"
                    )
                
                with col2:
                    days_after = st.number_input(
                        "**Days After Today**",
                        min_value=0,
                        max_value=365,
                        value=st.session_state.days_after,
                        help="Number of days to look ahead from today"
                    )
                
                with col3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Apply Interval Filter", use_container_width=True, key="apply_interval"):
                        st.session_state.days_before = days_before
                        st.session_state.days_after = days_after
                        st.session_state.current_page_services = 1
                        st.rerun()
                
                # Display interval info
                start_date = datetime.now().date() - timedelta(days=days_before)
                end_date = datetime.now().date() + timedelta(days=days_after)
                st.info(f"**📅 Showing services from {start_date} to {end_date}**")
            
            # Choose query based on current view
            if st.session_state.show_interval_search:
                # Use interval search query
                query = GET_SERVICES_BY_INTERVAL
                params = (st.session_state.days_before, st.session_state.days_after)
                df = pd.read_sql(query, display_conn, params=params)
                view_name = "Interval Search Results"
            else:
                # Use regular query for all services
                query = GET_ALL_SERVICES
                df = pd.read_sql(query, display_conn)
                view_name = "All Services"
            
            if not df.empty:
                # Download button at top right
                with col3:
                    csv = df.to_csv(index=False)
                    file_suffix = "services_interval" if st.session_state.show_interval_search else "services_all"
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name=f"{file_suffix}.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="download_services"
                    )
                
                # Display current view info
                if st.session_state.show_interval_search:
                    st.success(f"**🔍 Found {len(df)} services within the selected interval**")
                else:
                    st.info("**👁️ Current View: All Service Records**")
                
                # Custom CSS for beautiful table
                st.markdown("""
                <style>
                .custom-table {
                    border-collapse: collapse;
                    width: 100%;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    margin: 20px 0;
                }
                .custom-table th {
                    background-color: #1E1E1E;
                    color: white;
                    padding: 12px 15px;
                    text-align: left;
                    font-weight: bold;
                    border: none;
                }
                .custom-table td {
                    padding: 12px 15px;
                    border-bottom: 1px solid #ddd;
                }
                .custom-table tr:nth-child(even) {
                    background-color: #f8f9fa;
                }
                .custom-table tr:hover {
                    background-color: #e3f2fd;
                    transition: background-color 0.3s ease;
                }
                .custom-table tr:last-child td {
                    border-bottom: none;
                }
                .service-cost {
                    font-weight: bold;
                    color: #2E8B57;
                }
                .upcoming-service {
                    background-color: #fff3cd !important;
                }
                .past-service {
                    background-color: #f8f9fa !important;
                }
                </style>
                """, unsafe_allow_html=True)
                
                # Pagination system
                items_per_page = 10
                total_pages = max(1, (len(df) + items_per_page - 1) // items_per_page)
                
                if 'current_page_services' not in st.session_state:
                    st.session_state.current_page_services = 1
                
                # Current page info
                start_idx = (st.session_state.current_page_services - 1) * items_per_page
                end_idx = min(start_idx + items_per_page, len(df))
                
                st.info(f"**📊 Showing {start_idx + 1}-{end_idx} of {len(df)} total service records**")
                
                # Display current page data as HTML table
                current_page_data = df.iloc[start_idx:end_idx]
                
                # Format service cost and dates
                if not current_page_data.empty:
                    current_page_data = current_page_data.copy()
                    
                    # Format ServiceCost as currency
                    if 'ServiceCost' in current_page_data.columns:
                        current_page_data['ServiceCost'] = current_page_data['ServiceCost'].apply(
                            lambda x: f"£{float(x):,.2f}" if pd.notnull(x) and str(x).strip() != '' else "£0.00"
                        )
                    
                    # Format ServiceDate
                    if 'ServiceDate' in current_page_data.columns:
                        current_page_data['ServiceDate'] = pd.to_datetime(current_page_data['ServiceDate']).dt.strftime('%Y-%m-%d')
                
                # Convert to HTML with custom classes
                html_table = current_page_data.to_html(
                    index=False, 
                    classes='custom-table',
                    escape=False
                )
                st.markdown(html_table, unsafe_allow_html=True)
                
                # Page navigation BELOW the table - aligned to right
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col2:
                    if st.button("◀ Prev", use_container_width=True, 
                                disabled=st.session_state.current_page_services == 1,
                                key="prev_services"):
                        st.session_state.current_page_services -= 1
                        st.rerun()
                
                with col3:
                    if st.button("Next ▶", use_container_width=True,
                                disabled=st.session_state.current_page_services == total_pages,
                                key="next_services"):
                        st.session_state.current_page_services += 1
                        st.rerun()
                
                # Page indicator
                st.write(f"**Page {st.session_state.current_page_services} of {total_pages}**")
                
            else:
                if st.session_state.show_interval_search:
                    st.warning(f"📭 No service records found within the selected date interval.")
                else:
                    st.info("📭 No service records found in the database. Add your first service below!")

        except Exception as e:
            st.error(f"❌ Error fetching service data: {e}")
        finally:
            display_conn.close()
    else:
        st.error("🚫 Database connection failed.")
        
    # Add service record form
    st.markdown("---")
    st.subheader("➕ Add New Service")
    
    with st.container():
        # Get data for dropdowns
        dropdown_conn = get_connection()
        cars_options = {}
        staff_options = {}
        
        if dropdown_conn:
            try:
                # Get cars for dropdown
                cars_df = pd.read_sql(GET_ALL_CARS_FOR_SERVICES, dropdown_conn)
                cars_options = {f"{row['year']} {row['make']} {row['model']} (ID: {row['car_id']})": row['car_id'] 
                              for _, row in cars_df.iterrows()}
                
                # Get staff for dropdown
                staff_df = pd.read_sql(GET_ALL_STAFF_FOR_DROPDOWN, dropdown_conn)
                staff_options = {f"{row['staff_name']} (ID: {row['staff_id']})": row['staff_id'] 
                               for _, row in staff_df.iterrows()}
                
            except Exception as e:
                st.error(f"Error loading dropdown data: {e}")
            finally:
                dropdown_conn.close()
        else:
            st.error("Database connection failed for dropdowns")

        col1, col2 = st.columns(2)
        
        with col1:
            # Car dropdown
            if cars_options:
                selected_car = st.selectbox(
                    "**Car**", 
                    options=list(cars_options.keys()),
                    help="Select a car for service",
                    key="car_select_service"
                )
                car_id = cars_options[selected_car]
            else:
                st.warning("No cars found in database")
                car_id = st.number_input("**Car ID**", min_value=1, value=1, key="car_id_fallback_service")
            
            # Staff dropdown
            if staff_options:
                selected_staff = st.selectbox(
                    "**Service Staff**", 
                    options=list(staff_options.keys()),
                    help="Select the service staff member",
                    key="staff_select_service"
                )
                staff_id = staff_options[selected_staff]
            else:
                st.warning("No staff found in database")
                staff_id = st.number_input("**Staff ID**", min_value=1, value=1, key="staff_id_fallback_service")
            
            service_date = st.date_input("**Service Date**", value=datetime.now().date(), key="service_date")
            
        with col2:
            service_type = st.selectbox("**Service Type**", [
                "Software Update", "Full Service", "MOT", "Oil Change", 
                "Wheel Alignment", "Battery Replacement", "Cleaning", "Brake Service",
                "Tire Replacement", "Engine Diagnostic", "AC Service", "Body Repair"
            ], key="service_type_select")
            
            service_cost = st.number_input("**Service Cost (£)**", min_value=0.0, value=0.0, step=50.0, key="service_cost")
            notes = st.text_area("**Notes**", placeholder="e.g., Routine service, firmware update, etc.", key="service_notes")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("**Add Service Record**", type="primary", use_container_width=True, key="add_service"):
                if car_id and staff_id and service_type:
                    # Create a NEW connection for the insert operation
                    insert_conn = get_connection()
                    if insert_conn:
                        try:
                            cursor = insert_conn.cursor()  
            
                            # Prepare data for insertion
                            current_date = datetime.now().date()
                            
                            # Execute insert query
                            cursor.execute(INSERT_SERVICE, (
                                car_id, staff_id, service_date, service_type, service_cost,
                                notes
                            ))
                            
                            # Commit the transaction
                            insert_conn.commit()
                            
                            st.success(f"✅ Service record added successfully! Type: {service_type}")
                            st.info(f"""
                            **Service Details Saved:**
                            - Car ID: {car_id}
                            - Staff ID: {staff_id}
                            - Service Date: {service_date}
                            - Service Type: {service_type}
                            - Service Cost: £{service_cost:,.2f}
                            - Notes: {notes if notes else 'No notes provided'}
                            """)
                            
                            # Refresh page
                            st.rerun()
                            
                        except Exception as e:
                            # Rollback in case of error
                            insert_conn.rollback()
                            st.error(f"❌ Error saving service to database: {e}")
                            
                        finally:
                            # Always close the insert connection
                            insert_conn.close()
                    else:
                        st.error("❌ Database connection failed for saving service.")
                else:
                    st.warning("⚠️ Please fill in all required fields (Car, Staff, Service Type)")