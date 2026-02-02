#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test shadow ban functionality."""
import requests
import json

def test_shadow_ban():
    """Test shadow ban functionality."""
    base_url = "http://localhost:5000"
    
    try:
        # Login as admin
        print("Logging in as admin...")
        login_data = {
            "user": {
                "email": "admin@example.com",
                "password": "admin123"
            }
        }
        response = requests.post(f"{base_url}/api/users/login", json=login_data)
        
        if response.status_code == 200:
            result = response.json()
            admin_token = result['user']['token']
            print("✓ Admin login successful")
            
            # Get list of users
            print("\nGetting users...")
            headers = {"Authorization": f"Token {admin_token}"}
            response = requests.get(f"{base_url}/admin/users", headers=headers)
            
            if response.status_code == 200:
                print("✓ Users list retrieved")
                
                # Test shadow ban toggle on user2
                print("\nTesting shadow ban toggle...")
                response = requests.post(
                    f"{base_url}/admin/api/users/2/toggle-shadow-ban",
                    headers=headers
                )
                print(f"Shadow ban toggle status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"✓ Shadow ban toggled: {result['is_shadow_banned']}")
                else:
                    print(f"✗ Shadow ban failed: {response.text}")
                    
                # Test monitoring data
                print("\nTesting monitoring data...")
                response = requests.get(f"{base_url}/admin/api/monitoring-data", headers=headers)
                if response.status_code == 200:
                    data = response.json()
                    print(f"✓ Monitoring data: {len(data.get('status_counts', []))} status codes")
                else:
                    print(f"✗ Monitoring data failed: {response.text}")
            else:
                print(f"✗ Users list failed: {response.text}")
        else:
            print(f"✗ Admin login failed: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("✗ Server not running on localhost:5000")
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_shadow_ban()