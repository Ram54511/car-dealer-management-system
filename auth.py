# auth.py
import streamlit as st
import hashlib
from get_connection import get_connection 

class Authenticator:
    def __init__(self):
        self.init_db()
    
    def init_db(self):
        """Initialize the authentication tables in PostgreSQL"""
        conn = get_connection()
        if conn:
            try:
                cursor = conn.cursor()
                
                # Create users table if not exists
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS drivesmart.users (
                        user_id SERIAL PRIMARY KEY,
                        username VARCHAR(50) UNIQUE NOT NULL,
                        password_hash VARCHAR(255) NOT NULL,
                        role VARCHAR(20) NOT NULL,
                        full_name VARCHAR(100) NOT NULL,
                        email VARCHAR(100),
                        is_active BOOLEAN DEFAULT true,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Insert default users if not exists
                default_users = [
                    ('admin', 'admin123', 'admin', 'System Administrator', 'admin@drivesmart.com'),
                    ('editor', 'editor123', 'editor', 'Content Editor', 'editor@drivesmart.com'),
                    ('staff', 'staff123', 'staff', 'Service Staff', 'staff@drivesmart.com')
                ]
                
                for username, password, role, full_name, email in default_users:
                    cursor.execute('''
                        INSERT INTO drivesmart.users (username, password_hash, role, full_name, email)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (username) DO NOTHING
                    ''', (username, self._hash_password(password), role, full_name, email))
                
                conn.commit()
                
            except Exception as e:
                st.error(f"Error initializing auth database: {e}")
            finally:
                conn.close()
    
    def _hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username, password):
        """Authenticate user credentials"""
        conn = get_connection()
        if conn:
            try:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT user_id, username, password_hash, role, full_name, is_active
                    FROM drivesmart.users 
                    WHERE username = %s AND is_active = true
                ''', (username,))
                
                user = cursor.fetchone()
                
                if user and user[2] == self._hash_password(password):
                    return {
                        'id': user[0],
                        'username': user[1],
                        'role': user[3],
                        'full_name': user[4],
                        'is_active': user[5]
                    }
                return None
                
            except Exception as e:
                st.error(f"Authentication error: {e}")
                return None
            finally:
                conn.close()
        return None
    
    def has_permission(self, page):
        """Check if current user has permission to access the page"""
        if 'user' not in st.session_state:
            return False
        
        user_role = st.session_state.user['role']
        page_permissions = {
            'admin': ['home', 'cars', 'customers','staff', 'sales', 'services', 'reports', 'users'],
            'editor': ['home', 'cars', 'customers','staff', 'sales', 'services'],
            'staff': ['home', 'cars', 'customers']
        }
        
        return page in page_permissions.get(user_role, [])
    
    def get_all_users(self):
        """Get all users for admin management"""
        conn = get_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT user_id, username, role, full_name, email, is_active 
                    FROM drivesmart.users 
                    ORDER BY created_at DESC
                ''')
                users = cursor.fetchall()
                return users
            except Exception as e:
                st.error(f"Error fetching users: {e}")
                return []
            finally:
                conn.close()
        return []
    
    def create_user(self, username, password, role, full_name, email):
        """Create new user (admin only)"""
        conn = get_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO drivesmart.users (username, password_hash, role, full_name, email)
                    VALUES (%s, %s, %s, %s, %s)
                ''', (username, self._hash_password(password), role, full_name, email))
                conn.commit()
                return True
            except Exception as e:
                st.error(f"Error creating user: {e}")
                return False
            finally:
                conn.close()
        return False
    
    def update_user_status(self, user_id, is_active):
        """Update user active status"""
        conn = get_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE drivesmart.users 
                    SET is_active = %s 
                    WHERE user_id = %s
                ''', (is_active, user_id))
                conn.commit()
                return True
            except Exception as e:
                st.error(f"Error updating user: {e}")
                return False
            finally:
                conn.close()
        return False

# Create global authenticator instance
auth = Authenticator()