import streamlit as st
import pandas as pd
from datetime import datetime
from get_connection import get_connection 
from queries import GET_ALL_CARS, INSERT_CAR, GET_AVAILABLE_CARS 
from auth import auth

def show_cars():
    # permission check 
    if not auth.has_permission('cars'):
        st.error("🚫 Access Denied - You don't have permission to access the Cars page")
        st.info("Please contact administrator for access")
        return
    
    # Title and Download button in the same row
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        st.title("Cars Inventory")
    
    conn = get_connection()
    if conn:
        try:
            # Determine which query to use based on button state
            if 'show_available' not in st.session_state:
                st.session_state.show_available = False
            
            # Available Cars button
            with col2:
                available_text = "📋 Show All" if st.session_state.show_available else "Available Cars"
                if st.button(available_text, use_container_width=True, 
                           help="Toggle between all cars and available cars only"):
                    st.session_state.show_available = not st.session_state.show_available
                    st.session_state.current_page = 1 
                    st.rerun()
            
            # Choose query based on current view
            if st.session_state.show_available:
                query = GET_AVAILABLE_CARS
                view_name = "Available Cars"
            else:
                query = GET_ALL_CARS
                view_name = "All Cars"
            
            df = pd.read_sql(query, conn)
            
            if not df.empty:
                # Download button at top right
                with col3:
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name=f"{view_name.lower().replace(' ', '_')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                
                # Display current view info
                # st.info(f"**👁️ Current View: {view_name}** - Showing cars available for sale" if st.session_state.show_available else "**👁️ Current View: All Cars** - Showing all inventory")
                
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
                total_pages = max(1, (len(df) + items_per_page - 1) // items_per_page)
                
                if 'current_page' not in st.session_state:
                    st.session_state.current_page = 1
                
                # Current page info
                start_idx = (st.session_state.current_page - 1) * items_per_page
                end_idx = min(start_idx + items_per_page, len(df))
                
                st.info(f"**📊 Showing {start_idx + 1}-{end_idx} of {len(df)} total cars**")
                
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
                    if st.button("◀ Pre", use_container_width=True, 
                            disabled=st.session_state.current_page == 1,
                            help="Previous page"):
                        st.session_state.current_page -= 1
                        st.rerun()

                with col3:
                    if st.button("Next▶", use_container_width=True,
                            disabled=st.session_state.current_page == total_pages,
                            help="Next page"):
                        st.session_state.current_page += 1
                        st.rerun()
                
                # Page indicator
                st.write(f"**Page {st.session_state.current_page} of {total_pages}**")
                
            else:
                if st.session_state.show_available:
                    st.info("🚫 No available cars found in the database.")
                else:
                    st.info("📭 No cars found in the database.")

        except Exception as e:
            st.error(f"❌ Error fetching car data: {e}")
        finally:
            conn.close()
    else:
        st.error("Database connection failed.")
        
    # Add car form
    st.markdown("---")
    st.subheader("➕ Add New Car")
    
    with st.container():
        col1, col2 = st.columns(2)
        
        with col1:
            make = st.text_input("**Make**", placeholder="e.g., Toyota, Honda")
            model = st.text_input("**Model**", placeholder="e.g., Camry, Civic")
            year = st.selectbox("**Year**", list(range(2025, 1999, -1)))
            mileage = st.number_input("**Mileage**", min_value=0, value=0, step=1000, 
                                    help="Current mileage in miles/kilometers")
            fuel_type = st.selectbox("**Fuel Type**", ["Petrol", "Diesel", "Electric", "Hybrid", "CNG"])
            
        with col2:
            color = st.text_input("**Color**", placeholder="e.g., Red, Blue")
            price = st.number_input("**Price ($)**", min_value=0.0, value=0.0, step=1000.0)
            transmission = st.selectbox("**Transmission**", ["Automatic", "Manual"])
            purchase_date = st.date_input("**Purchase Date**", value=datetime.now().date())
            status = st.selectbox("**Status**", ["Available", "Sold", "Maintenance"])
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("**Add Car to Inventory**", type="primary", use_container_width=True):
                if make and model and color:
                    try:
                        # Get database connection
                        conn = get_connection()
                        if conn:
                            cursor = conn.cursor()
                            
                            # Prepare data for insertion
                            current_date = datetime.now().date()
                            
                            # Execute insert query
                            cursor.execute(INSERT_CAR, (
                                make, model, year, color, mileage, fuel_type, transmission, price, status, 
                                purchase_date
                            ))

                            # Commit the transaction
                            conn.commit()

                            st.success(f"✅ {year} {make} {model} added successfully to database!")
                            st.info(f"""
                            **Car Details Saved:**
                            - Make: {make}
                            - Model: {model}
                            - Year: {year}
                            - Color: {color}
                            - Mileage: {mileage}
                            - Fuel Type: {fuel_type}
                            - Transmission: {transmission}
                            - Purchase Date: {purchase_date}
                            - Price: ${price:,.2f}
                            - Status: {status}
                            """)
                            
                            # Clear form or refresh page
                            st.rerun()
                            
                        else:
                            st.error("Database connection failed. Could not save car.")
                            
                    except Exception as e:
                        st.error(f"Error saving car to database: {e}")
                        
                else:
                    st.warning("Please fill in all required fields (Make, Model, Color)")