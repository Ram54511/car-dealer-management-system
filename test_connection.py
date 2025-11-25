from get_connection import get_connection

def test_db():
    conn = get_connection()
    if conn:
        print("Database connected successfully!")
        conn.close()
    else:
        print("Connection failed.")

if __name__ == "__main__":
    test_db()
