import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from get_connection import get_connection
from queries import SUMMARY_OVERVIEW, REVENUE_OVERVIEW, TOP_PERFORMING_CAR, MONTHLY_SALES_PERFORMANCE, SERVICE_DEPARTMENT_ANALYSIS, CUSTOMER_INSIGHT, INVENTORY_STATUS

def show_reports():
    st.markdown("<h1 style='text-align: center;'>Dealership Reports Dashboard</h1>", unsafe_allow_html=True)

    conn = get_connection()
    if not conn:
        st.error("Database connection failed.")
        return

    try:
        # Summary Counts
        summary_query = SUMMARY_OVERVIEW
        summary_df = pd.read_sql(summary_query, conn)

        # revenue overview
        revenue_query = REVENUE_OVERVIEW
        revenue_df = pd.read_sql(revenue_query, conn)


        # Display Summary Stats
        st.subheader("Summary Overview")
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        col1.metric("Total Cars", int(summary_df['total_cars'][0]))
        col2.metric("Available Cars", int(summary_df['available_cars'][0]))
        col3.metric("Sold Cars", int(summary_df['sold_cars'][0]))
        col4.metric("Customers", int(summary_df['total_customers'][0]))
        col5.metric("Sales", int(summary_df['total_sales'][0]))
        col6.metric("Services", int(summary_df['total_services'][0]))

        st.markdown("""
        <div style='height: 2px; background: linear-gradient(90deg, #000000, #FF0000, #000000, #FF0000, #000000); margin: 1rem 0; border-radius: 3px;'></div>
        """, unsafe_allow_html=True) 

        # Display Revenue Metrics
        st.subheader("Revenue Overview")
        col1, col2, col3, col4 = st.columns(4)
        

        total_revenue = float(revenue_df['total_revenue'][0])
        service_revenue = float(revenue_df['total_service_revenue'][0])
        total_income = total_revenue + service_revenue
        

        col1.metric("Sales Revenue", f"£{total_revenue:,.2f}")
        col2.metric("Service Revenue", f"£{service_revenue:,.2f}")
        col3.metric("Total Income", f"£{total_income:,.2f}")
        col4.metric("Avg Sale Value", f"£{total_revenue/max(1, summary_df['total_sales'][0]):,.2f}")

        st.markdown("""
        <div style='height: 2px; background: linear-gradient(90deg, #000000, #FF0000, #000000, #FF0000, #000000); margin: 1rem 0; border-radius: 3px;'></div>
        """, unsafe_allow_html=True) 


        # top performing car
        top_cars_query = TOP_PERFORMING_CAR
        top_cars_df = pd.read_sql(top_cars_query, conn)

        if not top_cars_df.empty:
            st.subheader("Top Performing Cars")
            col1, col2 = st.columns(2)
            
            with col1:
                # Bar chart for units sold
                fig_units = px.bar(
                    top_cars_df, 
                    x='make', 
                    y='units_sold',
                    title='Units Sold by Make',
                    color='units_sold',
                    color_continuous_scale='blues'
                )
                st.plotly_chart(fig_units, use_container_width=True)
            
            with col2:
                # Bar chart for revenue
                fig_revenue = px.bar(
                    top_cars_df, 
                    x='make', 
                    y='total_revenue',
                    title='Revenue by Make (£)',
                    color='total_revenue',
                    color_continuous_scale='greens'
                )
                st.plotly_chart(fig_revenue, use_container_width=True)

        # monthly sales
        sales_by_month = MONTHLY_SALES_PERFORMANCE
        sales_df = pd.read_sql(sales_by_month, conn)

        if not sales_df.empty:
            st.subheader("Monthly Sales Performance")
            col1, col2 = st.columns(2)
            
            with col1:
                # Line chart for sales trend
                fig_trend = px.line(
                    sales_df, 
                    x="month", 
                    y="total_revenue",
                    title="Monthly Revenue Trend",
                    markers=True
                )
                fig_trend.update_traces(line=dict(color='#1E1E1E', width=3))
                st.plotly_chart(fig_trend, use_container_width=True)
            
            with col2:
                # Bar chart for sales count
                fig_count = px.bar(
                    sales_df,
                    x="month",
                    y="sales_count",
                    title="Monthly Sales Count",
                    color="sales_count",
                    color_continuous_scale='purples'
                )
                st.plotly_chart(fig_count, use_container_width=True)

        # Service Analysis 
        service_analysis = SERVICE_DEPARTMENT_ANALYSIS
        service_df = pd.read_sql(service_analysis, conn)

        if not service_df.empty:
            st.subheader("Service Department Analysis")
            col1, col2 = st.columns(2)
            
            with col1:
                # Pie chart for service distribution
                fig_pie = px.pie(
                    service_df,
                    values='service_count',
                    names='service_type',
                    title='Service Type Distribution'
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # Display service metrics
                st.metric("Most Popular Service", service_df.iloc[0]['service_type'])
                st.metric("Highest Revenue Service", service_df.iloc[0]['service_type'])
                st.metric("Average Service Cost", f"£{service_df['avg_cost'].mean():.2f}")

        # Insight for customers
        customer_insights = CUSTOMER_INSIGHT
        customer_df = pd.read_sql(customer_insights, conn)

        if not customer_df.empty:
            st.subheader("👥 Customer Insights")
            col1, col2, col3, col4 = st.columns(4)
            
            total_customers = customer_df['total_customers'][0]
            customers_with_sales = customer_df['customers_with_sales'][0]
            conversion_rate = (customers_with_sales / total_customers * 100) if total_customers > 0 else 0
            
            col1.metric("Total Customers", int(total_customers))
            col2.metric("Buying Customers", int(customers_with_sales))
            col3.metric("Conversion Rate", f"{conversion_rate:.1f}%")
            col4.metric("Avg Spend", f"£{customer_df['avg_customer_spend'][0]:,.2f}")

        # Inventory Status 
        inventory_status = INVENTORY_STATUS
        inventory_df = pd.read_sql(inventory_status, conn)

        if not inventory_df.empty:
            st.subheader("Inventory Status")
            col1, col2 = st.columns(2)
            
            with col1:
                # Inventory status pie chart
                fig_inventory = px.pie(
                    inventory_df,
                    values='count',
                    names='status',
                    title='Car Inventory Status'
                )
                st.plotly_chart(fig_inventory, use_container_width=True)
            
            with col2:
                # Inventory value metrics
                available_value = inventory_df[inventory_df['status'] == 'Available']['total_value'].sum()
                st.metric("Total Inventory Value", f"£{available_value:,.2f}")
                st.metric("Average Car Price", f"£{inventory_df['avg_price'].mean():,.2f}")

        #Download Comprehensive Report
        st.markdown("""
        <div style='height: 2px; background: linear-gradient(90deg, #000000, #FF0000, #000000, #FF0000, #000000); margin: 1rem 0; border-radius: 3px;'></div>
        """, unsafe_allow_html=True) 
        st.subheader("📥 Export Reports")
        
        # Create a comprehensive report dataframe
        report_data = {
            'Metric': [
                'Total Cars', 'Available Cars', 'Sold Cars', 'Total Customers',
                'Total Sales', 'Total Services', 'Sales Revenue', 'Service Revenue',
                'Total Income', 'Conversion Rate'
            ],
            'Value': [
                summary_df['total_cars'][0], summary_df['available_cars'][0],
                summary_df['sold_cars'][0], summary_df['total_customers'][0],
                summary_df['total_sales'][0], summary_df['total_services'][0],
                total_revenue, service_revenue, total_income, conversion_rate
            ]
        }
        report_df = pd.DataFrame(report_data)

        csv = report_df.to_csv(index=False)

        # Center the download button with smaller width
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            st.download_button(
                label="📊 Download Full Report",
                data=csv,
                file_name="dealership_comprehensive_report.csv",
                mime="text/csv",
                use_container_width=True
            )

    except Exception as e:
        st.error(f"Error generating reports: {e}")
    finally:
        conn.close()