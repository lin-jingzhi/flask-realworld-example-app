#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test shadow ban functionality with articles."""
import requests
import json

def test_shadow_ban_articles():
    """Test shadow ban functionality with articles."""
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
            
            # Login as regular user
            print("\nLogging in as regular user...")
            login_data = {
                "user": {
                    "email": "user1@example.com",
                    "password": "password123"
                }
            }
            response = requests.post(f"{base_url}/api/users/login", json=login_data)
            
            if response.status_code == 200:
                result = response.json()
                user_token = result['user']['token']
                print("✓ User login successful")
                
                # Test articles feed as regular user (should see shadow banned content)
                print("\nTesting articles feed as regular user...")
                headers = {"Authorization": f"Token {user_token}"}
                response = requests.get(f"{base_url}/api/articles/feed?limit=10", headers=headers)
                print(f"Feed status: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    articles = data.get('articles', [])
                    print(f"✓ Feed retrieved: {len(articles)} articles")
                
                # Test articles list as regular user
                print("\nTesting articles list as regular user...")
                response = requests.get(f"{base_url}/api/articles?limit=10", headers=headers)
                print(f"Articles list status: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    articles = data.get('articles', [])
                    print(f"✓ Articles list retrieved: {len(articles)} articles")
                
                # Test articles feed as admin (should see all content)
                print("\nTesting articles feed as admin...")
                headers = {"Authorization": f"Token {admin_token}"}
                response = requests.get(f"{base_url}/api/articles/feed?limit=10", headers=headers)
                print(f"Admin feed status: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    articles = data.get('articles', [])
                    print(f"✓ Admin feed retrieved: {len(articles)} articles")
                    
            else:
                print(f"✗ User login failed: {response.text}")
        else:
            print(f"✗ Admin login failed: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("✗ Server not running on localhost:5000")
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_shadow_ban_articles()