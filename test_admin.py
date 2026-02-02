#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test admin functionality with JWT token."""
import requests
import json

def test_admin_with_token():
    """Test admin functionality with JWT token."""
    base_url = "http://localhost:5000"
    
    try:
        # Test login
        print("Testing login...")
        login_data = {
            "user": {
                "email": "admin@example.com",
                "password": "admin123"
            }
        }
        response = requests.post(f"{base_url}/api/users/login", json=login_data)
        print(f"Login status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result['user']['token']
            print(f"✓ Login successful, token: {token[:20]}...")
            
            # Test admin dashboard
            print("\nTesting admin dashboard...")
            headers = {"Authorization": f"Token {token}"}
            response = requests.get(f"{base_url}/admin/", headers=headers)
            print(f"Admin dashboard status: {response.status_code}")
            if response.status_code == 200:
                print("✓ Admin dashboard accessible")
                print(f"Response length: {len(response.text)} characters")
            else:
                print(f"✗ Admin dashboard failed: {response.text[:200]}")
                
            # Test admin API endpoints
            print("\nTesting admin API endpoints...")
            
            # Test users endpoint
            response = requests.get(f"{base_url}/admin/users", headers=headers)
            print(f"Users endpoint status: {response.status_code}")
            
            # Test monitoring data
            response = requests.get(f"{base_url}/admin/api/monitoring-data", headers=headers)
            print(f"Monitoring data status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Monitoring data: {len(data.get('status_counts', []))} status codes, {len(data.get('latency_data', []))} endpoints")
            
        else:
            print(f"✗ Login failed: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("✗ Server not running on localhost:5000")
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_admin_with_token()