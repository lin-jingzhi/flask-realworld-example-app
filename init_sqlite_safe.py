#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Initialize database with SQLite directly - force overwrite."""
import sqlite3
import os
import sys
import time

def init_sqlite_db():
    """Initialize SQLite database with required tables."""
    db_path = os.path.join(os.path.dirname(__file__), 'dev.db')
    
    # Remove existing database if it exists
    try:
        if os.path.exists(db_path):
            os.remove(db_path)
            print("Removed existing dev.db")
            time.sleep(1)  # Wait a moment to ensure file is released
    except PermissionError:
        print("Could not remove existing database file, trying to connect anyway...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(80) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password BLOB,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            bio VARCHAR(300),
            image VARCHAR(120),
            is_shadow_banned BOOLEAN NOT NULL DEFAULT 0,
            is_admin BOOLEAN NOT NULL DEFAULT 0
        )
    ''')
    
    # Create userprofiles table
    cursor.execute('''
        CREATE TABLE userprofiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            bio VARCHAR(300),
            image VARCHAR(120),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Create system_logs table
    cursor.execute('''
        CREATE TABLE system_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            method VARCHAR(10) NOT NULL,
            path VARCHAR(500) NOT NULL,
            status_code INTEGER NOT NULL,
            duration_ms INTEGER NOT NULL,
            query_count INTEGER NOT NULL DEFAULT 0,
            query_time_ms INTEGER NOT NULL DEFAULT 0,
            remote_addr VARCHAR(45),
            user_agent VARCHAR(200),
            error_message TEXT
        )
    ''')
    
    # Insert admin user
    from werkzeug.security import generate_password_hash
    admin_password = generate_password_hash('admin123')
    
    cursor.execute('''
        INSERT INTO users (username, email, password, is_admin, is_shadow_banned)
        VALUES (?, ?, ?, ?, ?)
    ''', ('admin', 'admin@example.com', admin_password, 1, 0))
    
    admin_id = cursor.lastrowid
    
    # Insert admin profile
    cursor.execute('''
        INSERT INTO userprofiles (user_id, bio)
        VALUES (?, ?)
    ''', (admin_id, 'System Administrator'))
    
    # Insert test users
    for i in range(1, 4):
        user_password = generate_password_hash('password123')
        cursor.execute('''
            INSERT INTO users (username, email, password, is_admin, is_shadow_banned)
            VALUES (?, ?, ?, ?, ?)
        ''', (f'user{i}', f'user{i}@example.com', user_password, 0, 0))
        
        user_id = cursor.lastrowid
        cursor.execute('''
            INSERT INTO userprofiles (user_id, bio)
            VALUES (?, ?)
        ''', (user_id, f'Test user {i}'))
    
    # Insert sample system logs
    cursor.execute('''
        INSERT INTO system_logs (timestamp, method, path, status_code, duration_ms, query_count, query_time_ms, remote_addr, user_agent)
        VALUES 
        (datetime('now'), 'GET', '/api/articles', 200, 150, 3, 45, '127.0.0.1', 'Mozilla/5.0'),
        (datetime('now'), 'POST', '/api/users/login', 200, 250, 2, 80, '127.0.0.1', 'Mozilla/5.0'),
        (datetime('now'), 'GET', '/api/articles/feed', 500, 1200, 5, 300, '127.0.0.1', 'Mozilla/5.0')
    ''')
    
    conn.commit()
    conn.close()
    
    print("✓ SQLite database created successfully!")
    print("Database file: dev.db")
    print("\nAdmin login: admin@example.com / admin123")
    print("Test users: user1@example.com / password123")
    print("Test users: user2@example.com / password123")
    print("Test users: user3@example.com / password123")

if __name__ == '__main__':
    init_sqlite_db()