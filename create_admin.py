#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Create an admin user for testing."""
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from conduit.app import create_app
from conduit.extensions import db
from conduit.user.models import User
from conduit.settings import DevConfig

def create_admin_user():
    """Create an admin user for testing."""
    app = create_app(DevConfig)
    
    with app.app_context():
        # Check if admin user already exists
        admin_user = User.query.filter_by(username='admin').first()
        if admin_user:
            print("Admin user already exists!")
            return
        
        # Create admin user
        admin_user = User(
            username='admin',
            email='admin@example.com',
            is_admin=True,
            is_shadow_banned=False
        )
        admin_user.set_password('admin123')
        admin_user.save()
        
        print("Admin user created successfully!")
        print("Username: admin")
        print("Password: admin123")

def create_test_users():
    """Create some test users for shadow banning."""
    app = create_app(DevConfig)
    
    with app.app_context():
        for i in range(1, 4):
            username = f'user{i}'
            user = User.query.filter_by(username=username).first()
            if not user:
                user = User(
                    username=username,
                    email=f'{username}@example.com',
                    is_admin=False,
                    is_shadow_banned=False
                )
                user.set_password('password123')
                user.save()
                print(f"Created test user: {username}")

if __name__ == '__main__':
    create_admin_user()
    create_test_users()