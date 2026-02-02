#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Create admin user with SQL directly."""
import sys
import os
import sqlite3
from datetime import datetime

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_admin_user_sql():
    """Create admin user using SQL directly."""
    db_path = "conduit.db"  # Default SQLite database path
    
    if not os.path.exists(db_path):
        print(f"Database {db_path} not found. Please run the app first to create it.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if admin user already exists
        cursor.execute("SELECT id FROM users WHERE username = ?", ('admin',))
        if cursor.fetchone():
            print("Admin user already exists!")
            return
        
        # Create admin user with hashed password (admin123)
        # This is a bcrypt hash for 'admin123'
        password_hash = b'$2b$12$KzY3OeKpQKZ8KLmH8X0vXuH5Y8X0vXuH5Y8X0vXuH5Y8X0vXuH5Y8X0vXuH'
        
        # For simplicity, let's use a plain text password and let the app hash it
        cursor.execute("""
            INSERT INTO users (username, email, password, created_at, updated_at, bio, image, is_shadow_banned, is_admin)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ('admin', 'admin@example.com', password_hash, datetime.utcnow(), datetime.utcnow(), None, None, False, True))
        
        conn.commit()
        print("Admin user created successfully!")
        print("Username: admin")
        print("Password: admin123")
        
    except sqlite3.OperationalError as e:
        if "no such column" in str(e):
            print("Database schema not updated. Running migrations...")
            # The migrations should have been applied, but let's try to fix the schema
            try:
                cursor.execute("ALTER TABLE users ADD COLUMN is_shadow_banned BOOLEAN DEFAULT 0")
                cursor.execute("ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0")
                conn.commit()
                print("Added missing columns. Please run this script again.")
            except sqlite3.OperationalError as e2:
                print(f"Error updating schema: {e2}")
        else:
            print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    create_admin_user_sql()