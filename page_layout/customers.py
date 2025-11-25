import streamlit as st
import pandas as pd
from auth import auth
from get_connection import get_connection
from queries import GET_ALL_CUSTOMERS, INSERT_CUSTOMER, GET_SALES_WITH_SEARCH, GET_ALL_SALES

def show_customers():
    # permission check 
    if not auth.has_permission('cars'):
        st.error("🚫 Access Denied - You don't have permission to access the Cars page")
        st.info("Please contact administrator for access")
        return
    
    # Title and buttons in the same row
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        st.title("Customers & Sales")
    
    # Initialize session state for sales view
    if 'show_sales' not in st.session_state:
        st.session_state.show_sales = False
    if 'search_query' not in st.session_state:
        st.session_state.search_query = ""
    
    conn = get_connection()
    if conn:
        try:
            # Sales View button
            with col2:
                sales_text = "📋 Show Customers" if st.session_state.show_sales else "🚗 Sales History"
                if st.button(sales_text, use_container_width=True, 
                           help="Toggle between customers list and sales history"):
                    st.session_state.show_sales = not st.session_state.show_sales
                    st.session_state.current_page_customers = 1  # Reset to first page
                    st.rerun()
            
            # Search input for sales
            if st.session_state.show_sales:
                st.subheader("🔍 Search Sales")
                search_col1, search_col2 = st.columns([3, 1])
                with search_col1:
                    search_query = st.text_input(
                        "Search by customer name or sale date:",
                        value=st.session_state.search_query,
                        placeholder="Enter customer name or date (YYYY-MM-DD)...",
                        key="search_input"
                    )
                with search_col2:
                    if st.button("Search", use_container_width=True, key="search_button"):
                        st.session_state.search_query = search_query
                        st.session_state.current_page_customers = 1
                        st.rerun()
                
                # Clear search button
                if st.session_state.search_query:
                    clear_col1, clear_col2, clear_col3 = st.columns([2, 1, 2])
                    with clear_col2:
                        if st.button("Clear Search", use_container_width=True, key="clear_search"):
                            st.session_state.search_query = ""
                            st.session_state.current_page_customers = 1
                            st.rerun()
                    
                    st.info(f"**Searching for:** '{st.session_state.search_query}'")
            
            #query based on current view
            if st.session_state.show_sales:
                if st.session_state.search_query:
                    query = GET_SALES_WITH_SEARCH
                    search_param = f"%{st.session_state.search_query}%"
                    params = (search_param, search_param, search_param, search_param) 
                    view_name = "Sales Search Results"

                    cursor = conn.cursor()
                    cursor.execute(query, params)
                    data = cursor.fetchall() 
                    columns = [desc[0] for desc in cursor.description] 
                    df = pd.DataFrame(data, columns=columns)
                else:
                    query = GET_ALL_SALES
                    df = pd.read_sql(query, conn)
                    view_name = "All Sales"
            else:
                query = GET_ALL_CUSTOMERS
                df = pd.read_sql(query, conn)
                view_name = "All Customers"
            
            if not df.empty:
                # Download button at top right
                with col3:
                    csv = df.to_csv(index=False)
                    file_suffix = "sales" if st.session_state.show_sales else "customers"
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name=f"{file_suffix}_data.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="download_data"
                    )
                
                # Display current view info
                if st.session_state.show_sales:
                    if st.session_state.search_query:
                        st.success(f"**🔍 Found {len(df)} sales records matching your search**")
                    else:
                        st.info("**👁️ Current View: Sales History** - All sales records")
                else:
                    st.info("**👁️ Current View: Customers List** - All registered customers")
                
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
                .sales-price {
                    font-weight: bold;
                    color: #2E8B57;
                }
                </style>
                """, unsafe_allow_html=True)
                
                # Pagination system
                items_per_page = 10
                total_pages = max(1, (len(df) + items_per_page - 1) // items_per_page)
                
                if 'current_page_customers' not in st.session_state:
                    st.session_state.current_page_customers = 1
                
                # Current page info
                start_idx = (st.session_state.current_page_customers - 1) * items_per_page
                end_idx = min(start_idx + items_per_page, len(df))
                
                record_type = "sales" if st.session_state.show_sales else "customers"
                st.info(f"**📊 Showing {start_idx + 1}-{end_idx} of {len(df)} total {record_type}**")
                
                # Display current page data as HTML table
                current_page_data = df.iloc[start_idx:end_idx]
                
                # Format sales price if in sales view and SalePrice column exists
                if (st.session_state.show_sales and 'SalePrice' in current_page_data.columns and 
                    not current_page_data.empty):
                    current_page_data = current_page_data.copy()
                    current_page_data['SalePrice'] = current_page_data['SalePrice'].apply(
                        lambda x: f"${float(x):,.2f}" if pd.notnull(x) and str(x).strip() != '' else "$0.00"
                    )
                
                # Format SaleDate if it exists
                if (st.session_state.show_sales and 'SaleDate' in current_page_data.columns and 
                    not current_page_data.empty):
                    current_page_data = current_page_data.copy()
                    try:
                        current_page_data['SaleDate'] = pd.to_datetime(current_page_data['SaleDate']).dt.strftime('%Y-%m-%d')
                    except:
                        pass 
                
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
                               disabled=st.session_state.current_page_customers == 1,
                               key="prev_customers"):
                        st.session_state.current_page_customers -= 1
                        st.rerun()
                
                with col3:
                    if st.button("Next ▶", use_container_width=True,
                               disabled=st.session_state.current_page_customers == total_pages,
                               key="next_customers"):
                        st.session_state.current_page_customers += 1
                        st.rerun()
                
                # Page indicator
                st.write(f"**Page {st.session_state.current_page_customers} of {total_pages}**")
                
            else:
                if st.session_state.show_sales:
                    if st.session_state.search_query:
                        st.warning(f"🔍 No sales records found matching '{st.session_state.search_query}'")
                    else:
                        st.info("📭 No sales records found in the database.")
                else:
                    st.info("📭 No customers found in the database.")

        except Exception as e:
            st.error(f"Error fetching data: {e}")
            st.error("Please check that the required database tables and data exist.")
        finally:
            conn.close()
    else:
        st.error("Database connection failed.")
        
    # Add customer form (only show when in customers view)
    if not st.session_state.show_sales:
        st.markdown("---")
        st.subheader("➕ Add New Customer")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                firstname = st.text_input("**First Name**", placeholder="e.g., John", key="first_name")
                lastname = st.text_input("**Last Name**", placeholder="e.g., Doe", key="last_name")
                email = st.text_input("**Email**", placeholder="e.g., john.doe@email.com", key="email")
                city = st.text_input("**City**", placeholder="e.g., New York", key="city")
                
            with col2:
                phone = st.text_input("**Phone**", placeholder="e.g., +1-234-567-8900", key="phone")
                address = st.text_area("**Address**", placeholder="e.g., 123 Main St", key="address")
                postcode = st.text_input("**Postcode**", placeholder="e.g., 10001", key="postcode")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("**Add Customer**", type="primary", use_container_width=True, key="add_customer"):
                    if firstname and lastname and email:
                        try:
                            # Get database connection
                            conn = get_connection()
                            if conn:
                                cursor = conn.cursor()
                                    
                                # Execute insert query
                                cursor.execute(INSERT_CUSTOMER, (
                                    firstname, lastname, address, city, postcode, phone, email))
                                
                                # Commit the transaction
                                conn.commit()
                                
                                st.success(f"✅ Customer {firstname} {lastname} added successfully to database!")
                                st.info(f"""
                                **Customer Details Saved:**
                                - Name: {firstname} {lastname}
                                - Email: {email}
                                - Phone: {phone}
                                - Address: {address}
                                - City: {city}
                                - Postcode: {postcode}
                                """)
                                
                                # Clear form or refresh page
                                st.rerun()
                            else:
                                st.error("❌ Database connection failed. Could not save customer.")
                                
                        except Exception as e:
                            st.error(f"❌ Error saving customer to database: {e}")
                            
                    else:
                        st.warning("⚠️ Please fill in all required fields (First Name, Last Name, Email)")