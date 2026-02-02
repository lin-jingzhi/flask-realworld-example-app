#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Database initialization and migration script."""
import os
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from flask_migrate import upgrade, migrate, init, stamp
from conduit.app import create_app
from conduit.extensions import db
from conduit.settings import DevConfig

def init_db():
    """Initialize the database and run migrations."""
    app = create_app(DevConfig)
    
    with app.app_context():
        # Create migration repository if it doesn't exist
        if not os.path.exists('migrations'):
            print("Creating migration repository...")
            init()
        
        # Create database tables
        print("Creating database tables...")
        db.create_all()
        
        # Stamp the database with current migration version
        print("Stamping database with current migration version...")
        stamp()
        
        # Run migrations
        print("Running migrations...")
        upgrade()
        
        print("Database initialization complete!")

if __name__ == '__main__':
    init_db()