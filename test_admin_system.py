#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test admin functionality with proper models."""
import requests
import json

def test_admin_system():
    """Test the complete admin system with monitoring and user management."""
    base_url = "http://localhost:5000"
    
    try:
        # Test 1: Login as admin
        print("=== Testing Admin Login ===")
        login_data = {
            "user": {
                "email": "admin@example.com",
                "password": "admin123"
            }
        }
        response = requests.post(f"{base_url}/api/users/login", json=login_data)
        
        if response.status_code != 200:
            print(f"✗ Admin login failed: {response.status_code} - {response.text}")
            return False
            
        result = response.json()
        admin_token = result['user']['token']
        print(f"✓ Admin login successful, token: {admin_token[:20]}...")
        
        # Test 2: Access admin dashboard
        print("\n=== Testing Admin Dashboard ===")
        headers = {"Authorization": f"Token {admin_token}"}
        response = requests.get(f"{base_url}/admin/", headers=headers)
        
        if response.status_code != 200:
            print(f"✗ Admin dashboard failed: {response.status_code} - {response.text}")
            return False
            
        print(f"✓ Admin dashboard accessible ({len(response.text)} chars)")
        
        # Test 3: Get users list
        print("\n=== Testing User Management ===")
        response = requests.get(f"{base_url}/admin/api/users", headers=headers)
        
        if response.status_code != 200:
            print(f"✗ Users API failed: {response.status_code} - {response.text}")
            return False
            
        users_data = response.json()
        print(f"✓ Users API working, found {len(users_data['users'])} users")
        
        # Test 4: Toggle shadow ban
        if users_data['users']:
            test_user = users_data['users'][0]
            if test_user['id'] != 1:  # Don't test on admin user
                print(f"\n=== Testing Shadow Ban Toggle for {test_user['username']} ===")
                response = requests.post(
                    f"{base_url}/admin/api/users/{test_user['id']}/toggle-shadow-ban",
                    headers=headers
                )
                
                if response.status_code != 200:
                    print(f"✗ Shadow ban toggle failed: {response.status_code} - {response.text}")
                    return False
                    
                result = response.json()
                print(f"✓ Shadow ban toggled: {result['is_shadow_banned']}")
                
                # Toggle back
                response = requests.post(
                    f"{base_url}/admin/api/users/{test_user['id']}/toggle-shadow-ban",
                    headers=headers
                )
                print(f"✓ Shadow ban restored: {response.json()['is_shadow_banned']}")
        
        # Test 5: Get monitoring data
        print("\n=== Testing Monitoring Data ===")
        response = requests.get(f"{base_url}/admin/api/monitoring-data", headers=headers)
        
        if response.status_code != 200:
            print(f"✗ Monitoring data failed: {response.status_code} - {response.text}")
            return False
            
        monitoring_data = response.json()
        print(f"✓ Monitoring data retrieved:")
        print(f"  - Performance stats: {monitoring_data['performance_stats']}")
        print(f"  - Status codes: {len(monitoring_data['status_counts'])} entries")
        print(f"  - Recent errors: {len(monitoring_data['recent_errors'])} entries")
        
        # Test 6: Access users management page
        print("\n=== Testing Users Management Page ===")
        response = requests.get(f"{base_url}/admin/users", headers=headers)
        
        if response.status_code != 200:
            print(f"✗ Users page failed: {response.status_code} - {response.text}")
            return False
            
        print(f"✓ Users management page accessible ({len(response.text)} chars)")
        
        print("\n=== All Tests Passed! ===")
        return True
        
    except requests.exceptions.ConnectionError:
        print("✗ Server not running on localhost:5000")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_admin_system()
    exit(0 if success else 1)