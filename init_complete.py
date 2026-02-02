#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Initialize database with admin user and system logs table."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from conduit.app import create_app
from conduit.extensions import db
from conduit.admin.models import SystemLog
from conduit.user.models import User
from conduit.profile.models import UserProfile
from datetime import datetime

def init_database():
    """Initialize database with all tables."""
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✓ Database tables created")
        
        # Check if admin user exists
        admin_user = User.query.filter_by(email='admin@example.com').first()
        if not admin_user:
            # Create admin user
            admin_user = User(
                username='admin',
                email='admin@example.com',
                is_admin=True,
                is_shadow_banned=False
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            
            # Create admin profile
            admin_profile = UserProfile(
                user=admin_user,
                bio='System Administrator'
            )
            db.session.add(admin_profile)
            
            db.session.commit()
            print("✓ Admin user created: admin@example.com / admin123")
        else:
            print("✓ Admin user already exists")
        
        # Create some test users
        for i in range(1, 4):
            email = f'user{i}@example.com'
            user = User.query.filter_by(email=email).first()
            if not user:
                user = User(
                    username=f'user{i}',
                    email=email,
                    is_admin=False,
                    is_shadow_banned=False
                )
                user.set_password('password123')
                db.session.add(user)
                
                profile = UserProfile(
                    user=user,
                    bio=f'Test user {i}'
                )
                db.session.add(profile)
        
        db.session.commit()
        print("✓ Test users created")
        
        # Create some system logs for testing
        if SystemLog.query.count() == 0:
            logs = [
                SystemLog(
                    timestamp=datetime.utcnow(),
                    method='GET',
                    path='/api/articles',
                    status_code=200,
                    duration_ms=150,
                    query_count=3,
                    query_time_ms=45,
                    remote_addr='127.0.0.1',
                    user_agent='Mozilla/5.0'
                ),
                SystemLog(
                    timestamp=datetime.utcnow(),
                    method='POST',
                    path='/api/users/login',
                    status_code=200,
                    duration_ms=250,
                    query_count=2,
                    query_time_ms=80,
                    remote_addr='127.0.0.1',
                    user_agent='Mozilla/5.0'
                ),
                SystemLog(
                    timestamp=datetime.utcnow(),
                    method='GET',
                    path='/api/articles/feed',
                    status_code=500,
                    duration_ms=1200,
                    query_count=5,
                    query_time_ms=300,
                    remote_addr='127.0.0.1',
                    user_agent='Mozilla/5.0',
                    error_message='Database connection timeout'
                )
            ]
            
            for log in logs:
                db.session.add(log)
            
            db.session.commit()
            print("✓ Sample system logs created")
        else:
            print("✓ System logs already exist")
        
        print("\n🎉 Database initialization complete!")
        print("Admin login: admin@example.com / admin123")
        print("Test users: user1@example.com / password123")
        print("Test users: user2@example.com / password123")
        print("Test users: user3@example.com / password123")

if __name__ == '__main__':
    init_database()