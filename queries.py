# Get all the cars
GET_ALL_CARS="SELECT * FROM drivesmart.cars ORDER BY car_id;"

# get available cars 
GET_AVAILABLE_CARS ="""
SELECT car_id, Make, Model, Year, Colour, Price
FROM drivesmart.Cars
WHERE Status = 'Available'
ORDER BY Price DESC;
"""

# get all the customers
GET_ALL_CUSTOMERS="SELECT * FROM drivesmart.customers ORDER BY customer_id;"


# get all sales
GET_ALL_SALES="""
        SELECT 
            cu.FirstName || ' ' || cu.LastName AS Customer,
            c.Make, 
            c.Model, 
            s.sale_date AS SaleDate, 
            s.SalePrice
        FROM drivesmart.Customers cu
        JOIN drivesmart.Sales s ON cu.customer_id = s.customer_id
        JOIN drivesmart.Cars c ON s.car_id = c.car_id
        ORDER BY s.sale_date DESC, cu.LastName;
"""

# get all services
GET_ALL_SERVICES="""SELECT 
                    c.make || ' ' || c.model AS car,
                    st.firstname || ' ' || st.lastname AS staff,
                    s.service_date,
                    s.service_type,
                    s.service_cost,
                    s.notes
                FROM drivesmart.services s
                JOIN drivesmart.cars c ON s.car_id = c.car_id
                JOIN drivesmart.staff st ON s.staff_id = st.staff_id
                ORDER BY s.service_date DESC;"""


# summary query for summary overview in report
SUMMARY_OVERVIEW =  """
            SELECT 
                (SELECT COUNT(*) FROM drivesmart.cars) AS total_cars,
                (SELECT COUNT(*) FROM drivesmart.customers) AS total_customers,
                (SELECT COUNT(*) FROM drivesmart.sales) AS total_sales,
                (SELECT COUNT(*) FROM drivesmart.services) AS total_services,
                (SELECT COUNT(*) FROM drivesmart.cars WHERE status = 'Available') AS available_cars,
                (SELECT COUNT(*) FROM drivesmart.cars WHERE status = 'Sold') AS sold_cars;
        """

# total revenue for report
REVENUE_OVERVIEW = """
            SELECT 
                COALESCE(SUM(saleprice), 0) AS total_revenue,
                COALESCE(SUM(service_cost), 0) AS total_service_revenue
            FROM drivesmart.sales s
            LEFT JOIN drivesmart.services sv ON s.car_id = sv.car_id;
        """

# total performing car
TOP_PERFORMING_CAR = """
            SELECT 
                c.make,
                c.model,
                COUNT(s.sale_id) as units_sold,
                SUM(s.saleprice) as total_revenue
            FROM drivesmart.sales s
            JOIN drivesmart.cars c ON s.car_id = c.car_id
            GROUP BY c.make, c.model
            ORDER BY total_revenue DESC
            LIMIT 10;
        """

# monthly sales performance
MONTHLY_SALES_PERFORMANCE = """
            SELECT 
                TO_CHAR(sale_date, 'Mon YYYY') AS month,
                COUNT(sale_id) as sales_count,
                SUM(saleprice) AS total_revenue
            FROM drivesmart.sales
            GROUP BY month
            ORDER BY MIN(sale_date);
        """

# service analysis of department
SERVICE_DEPARTMENT_ANALYSIS = """
            SELECT 
                service_type,
                COUNT(*) as service_count,
                AVG(service_cost) as avg_cost,
                SUM(service_cost) as total_revenue
            FROM drivesmart.services
            WHERE service_cost > 0
            GROUP BY service_type
            ORDER BY total_revenue DESC;
        """

# customer insight
CUSTOMER_INSIGHT = """
            SELECT 
                COUNT(DISTINCT c.customer_id) as total_customers,
                COUNT(DISTINCT CASE WHEN s.customer_id IS NOT NULL THEN s.customer_id END) as customers_with_sales,
                AVG(s.saleprice) as avg_customer_spend
            FROM drivesmart.customers c
            LEFT JOIN drivesmart.sales s ON c.customer_id = s.customer_id;
        """

# filter by customer name and sale date
GET_SALES_WITH_SEARCH = """
        SELECT 
            cu.FirstName || ' ' || cu.LastName AS Customer,
            c.Make, 
            c.Model, 
            s.sale_date AS SaleDate, 
            s.SalePrice
            FROM drivesmart.Customers cu
            JOIN drivesmart.Sales s ON cu.customer_id = s.customer_id
            JOIN drivesmart.Cars c ON s.car_id = c.car_id where cu.firstname LIKE 'John';
                            """
# inventory status 
INVENTORY_STATUS = """
            SELECT 
                status,
                COUNT(*) as count,
                AVG(price) as avg_price,
                SUM(price) as total_value
            FROM drivesmart.cars
            GROUP BY status;
        """

# insert car
INSERT_CAR = """
INSERT INTO drivesmart.cars (
    make, model, year, colour, mileage, fuel_type, transmission, price, status, purchase_date
) 
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# insert customer
INSERT_CUSTOMER = """
INSERT INTO drivesmart.customers (
    firstname, lastname, address, city, postcode, phone, email
) 
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""

# get all the list of customer
GET_ALL_CUSTOMERS_FOR_DROPDOWN = "SELECT customer_id, firstname, lastname FROM drivesmart.customers ORDER BY firstname, lastname"

# get all the list of cars
GET_ALL_CARS_FOR_DROPDOWN = "SELECT car_id, make, model, year FROM drivesmart.cars WHERE status = 'Available' ORDER BY make, model"

# get all the staff name
GET_ALL_STAFF_FOR_DROPDOWN = "SELECT staff_id, firstname || ' ' || lastname as staff_name FROM drivesmart.staff ORDER BY staff_name"

# insert all the detail of sales
INSERT_SALE = """
    INSERT INTO drivesmart.sales (
        customer_id, car_id, staff_id, sale_date, saleprice, 
        paymentmethod
    ) 
    VALUES (%s, %s, %s, %s, %s, %s)
    """


# For services page
GET_ALL_CARS_FOR_SERVICES = "SELECT car_id, make, model, year FROM drivesmart.cars ORDER BY make, model"

# insert all data in service
INSERT_SERVICE = """
INSERT INTO drivesmart.services (
    car_id, staff_id, service_date, service_type, service_cost, notes
) 
VALUES (%s, %s, %s, %s, %s, %s)
"""


UPDATE_SERVICE = """
UPDATE services 
SET car_id = %s, staff_id = %s, service_date = %s, service_type = %s, 
    service_cost = %s, notes = %s, is_active = %s
WHERE service_id = %s
"""

UPDATE_SERVICE_STATUS = """
UPDATE services 
SET is_active = %s
WHERE service_id = %s
"""

DELETE_SERVICE = "DELETE FROM services WHERE service_id = %s"

# for the service histories interval
GET_SERVICES_BY_INTERVAL = """
SELECT c.Make, c.Model, s.service_date, s.service_type, s.service_cost
FROM drivesmart.Cars c
JOIN drivesmart.Services s ON c.car_id = s.car_id
WHERE s.service_date BETWEEN CURRENT_DATE - INTERVAL '%s days' 
                        AND CURRENT_DATE + INTERVAL '%s days'
ORDER BY s.service_date
"""