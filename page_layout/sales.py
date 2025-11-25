import streamlit as st
import pandas as pd
from get_connection import get_connection
from datetime import datetime
from queries import GET_ALL_SALES, GET_ALL_CUSTOMERS_FOR_DROPDOWN, GET_ALL_CARS_FOR_DROPDOWN, GET_ALL_STAFF_FOR_DROPDOWN, INSERT_SALE

def show_sales():
    # Title and Download button in the same row
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.title("Sales Records")
    
    # First connection for displaying sales records
    display_conn = get_connection()
    if display_conn:
        try:
            query = GET_ALL_SALES
            df = pd.read_sql(query, display_conn)
            
            if not df.empty:
                # Download button at top right
                with col2:
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name="sales_records.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="download_sales"
                    )
                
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
                </style>
                """, unsafe_allow_html=True)
                
                # Pagination system
                items_per_page = 10
                total_pages = max(1, (len(df) + items_per_page - 1))
                
                if 'current_page_sales' not in st.session_state:
                    st.session_state.current_page_sales = 1
                
                # Current page info
                start_idx = (st.session_state.current_page_sales - 1) * items_per_page
                end_idx = min(start_idx + items_per_page, len(df))
                
                st.info(f"**📊 Showing {start_idx + 1}-{end_idx} of {len(df)} total sales records**")
                
                # Display current page data as HTML table
                current_page_data = df.iloc[start_idx:end_idx]
                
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
                               disabled=st.session_state.current_page_sales == 1,
                               key="prev_sales"):
                        st.session_state.current_page_sales -= 1
                        st.rerun()
                
                with col3:
                    if st.button("Next ▶", use_container_width=True,
                               disabled=st.session_state.current_page_sales == total_pages,
                               key="next_sales"):
                        st.session_state.current_page_sales += 1
                        st.rerun()
                
                # Page indicator
                st.write(f"**Page {st.session_state.current_page_sales} of {total_pages}**")
                
            else:
                st.info("📭 No sales records found in the database.")

        except Exception as e:
            st.error(f"❌ Error fetching sales data: {e}")
        finally:
            display_conn.close()
    else:
        st.error("🚫 Database connection failed.")
        
    # Add sales record form
    st.markdown("---")
    st.subheader("➕ Add New Sale")
    
    with st.container():
        # Get data for dropdowns - SECOND CONNECTION
        dropdown_conn = get_connection()
        if dropdown_conn:
            try:
                # Get customers for dropdown
                customers_df = pd.read_sql(GET_ALL_CUSTOMERS_FOR_DROPDOWN, dropdown_conn)
                customers_options = {f"{row['firstname']} {row['lastname']} (ID: {row['customer_id']})": row['customer_id'] 
                                   for _, row in customers_df.iterrows()}
                
                # Get cars for dropdown
                cars_df = pd.read_sql(GET_ALL_CARS_FOR_DROPDOWN, dropdown_conn)
                cars_options = {f"{row['year']} {row['make']} {row['model']} (ID: {row['car_id']})": row['car_id'] 
                              for _, row in cars_df.iterrows()}
                
                # Get staff for dropdown
                staff_df = pd.read_sql(GET_ALL_STAFF_FOR_DROPDOWN, dropdown_conn)
                staff_options = {f"{row['staff_name']} (ID: {row['staff_id']})": row['staff_id'] 
                               for _, row in staff_df.iterrows()}
                
            except Exception as e:
                st.error(f"Error loading dropdown data: {e}")
                customers_options = {}
                cars_options = {}
                staff_options = {}
            finally:
                dropdown_conn.close()
        else:
            st.error("Database connection failed")
            customers_options = {}
            cars_options = {}
            staff_options = {}

        col1, col2 = st.columns(2)
        
        with col1:
            # Customer dropdown
            if customers_options:
                selected_customer = st.selectbox(
                    "**Customer**", 
                    options=list(customers_options.keys()),
                    help="Select a customer from the list",
                    key="customer_select"
                )
                customer_id = customers_options[selected_customer]
            else:
                st.warning("No customers found in database")
                customer_id = st.number_input("**Customer ID**", min_value=1, value=1, key="customer_id_input")
            
            # Car dropdown
            if cars_options:
                selected_car = st.selectbox(
                    "**Car**", 
                    options=list(cars_options.keys()),
                    help="Select a car from available inventory",
                    key="car_select"
                )
                car_id = cars_options[selected_car]
            else:
                st.warning("No available cars found in database")
                car_id = st.number_input("**Car ID**", min_value=1, value=1, key="car_id_input")
            
            sale_date = st.date_input("**Sale Date**", value=datetime.now().date(), key="sale_date_input")
            
        with col2:
            # Staff dropdown
            if staff_options:
                selected_staff = st.selectbox(
                    "**Sales Staff**", 
                    options=list(staff_options.keys()),
                    help="Select the sales staff member",
                    key="staff_select"
                )
                staff_id = staff_options[selected_staff]
            else:
                st.warning("No staff found in database")
                staff_id = st.number_input("**Staff ID**", min_value=1, value=1, key="staff_id_input")
            
            sale_amount = st.number_input("**Sale Amount (£)**", min_value=0.0, value=0.0, step=1000.0, key="sale_amount_input")
            payment_method = st.selectbox("**Payment Method**", ["Card","Cash", "Finance"], key="payment_method_select")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("**Add Sale Record**", type="primary", use_container_width=True, key="add_sale"):
                if customer_id and car_id and staff_id and sale_amount > 0:
                    try:
                        # THIRD CONNECTION for inserting data
                        insert_conn = get_connection()
                        if insert_conn:
                            cursor = insert_conn.cursor()  
            
                            # Execute insert query
                            cursor.execute(INSERT_SALE, (
                                customer_id, car_id, staff_id, sale_date, sale_amount,
                                payment_method
                            ))
                            
                            # Update car status to 'Sold'
                            # update_car_query = "UPDATE cars SET status = 'Sold' WHERE car_id = %s"
                            # cursor.execute(update_car_query, (car_id,))
                            
                            # Commit the transaction
                            insert_conn.commit()
                            
                            st.success(f"✅ Sale record added successfully! Amount: £{sale_amount:,.2f}")
                            st.info(f"""
                            **Sale Details Saved:**
                            - Customer ID: {customer_id}
                            - Car ID: {car_id}
                            - Staff ID: {staff_id}
                            - Sale Date: {sale_date}
                            - Sale Amount: £{sale_amount:,.2f}
                            - Payment Method: {payment_method}
                            """)
                            
                            # Close the insert connection
                            insert_conn.close()
                            
                            # Refresh page
                            st.rerun()
                        else:
                            st.error("❌ Database connection failed for saving sale.")
                            
                    except Exception as e:
                        st.error(f"❌ Error saving sale to database: {e}")
                        # Rollback if connection exists
                        if 'insert_conn' in locals() and insert_conn:
                            insert_conn.rollback()
                            insert_conn.close()
                else:
                    st.warning("⚠️ Please fill in all required fields with valid values")