#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test script to check server functionality."""
import requests
import json

def test_server():
    """Test basic server functionality."""
    base_url = "http://localhost:5000"
    
    try:
        # Test basic endpoint
        print("Testing /api/tags...")
        response = requests.get(f"{base_url}/api/tags")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ Tags endpoint working")
        else:
            print(f"✗ Tags endpoint failed: {response.text}")
        
        # Test login
        print("\nTesting login...")
        login_data = {
            "user": {
                "email": "admin@example.com",
                "password": "admin123"
            }
        }
        response = requests.post(f"{base_url}/api/users/login", json=login_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            token = result['user']['token']
            print(f"✓ Login successful, token: {token[:20]}...")
            
            # Test admin dashboard
            print("\nTesting admin dashboard...")
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.get(f"{base_url}/admin/", headers=headers)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print("✓ Admin dashboard accessible")
            else:
                print(f"✗ Admin dashboard failed: {response.text}")
                
        else:
            print(f"✗ Login failed: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("✗ Server not running on localhost:5000")
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == '__main__':
    test_server()