#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Simple database initialization script."""
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from conduit.app import create_app
from conduit.extensions import db
from conduit.settings import DevConfig

def init_simple():
    """Initialize database with simple approach."""
    app = create_app(DevConfig)
    
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            print("Database tables created successfully!")
            
            # Apply migrations manually for the new columns
            from sqlalchemy import text
            
            # Check if columns exist
            result = db.session.execute(text("PRAGMA table_info(users)"))
            columns = [row[1] for row in result.fetchall()]
            
            if 'is_shadow_banned' not in columns:
                db.session.execute(text("ALTER TABLE users ADD COLUMN is_shadow_banned BOOLEAN DEFAULT 0"))
                print("Added is_shadow_banned column")
            
            if 'is_admin' not in columns:
                db.session.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0"))
                print("Added is_admin column")
            
            # Create system_logs table
            db.session.execute(text("""
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    endpoint VARCHAR(255) NOT NULL,
                    method VARCHAR(10) NOT NULL,
                    status_code INTEGER NOT NULL,
                    latency_ms FLOAT NOT NULL,
                    timestamp DATETIME NOT NULL
                )
            """))
            
            # Create index
            db.session.execute(text("CREATE INDEX IF NOT EXISTS ix_system_logs_timestamp ON system_logs(timestamp)"))
            
            db.session.commit()
            print("Database schema updated successfully!")
            
        except Exception as e:
            print(f"Error: {e}")
            db.session.rollback()

if __name__ == '__main__':
    init_simple()