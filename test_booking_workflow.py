#!/usr/bin/env python3
"""
Test script for booking workflow functionality
"""
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from utils.database_enhanced import DatabaseManager
from datetime import date, timedelta

def test_database_operations():
    """Test basic database operations"""
    print("🧪 Testing Database Operations...")
    
    try:
        db = DatabaseManager()
        
        # Test 1: Get all bus stops
        print("\n📍 Testing bus stops retrieval...")
        stops = db.get_all_bus_stops()
        print(f"✅ Found {len(stops)} bus stops")
        for stop in stops[:3]:  # Show first 3
            print(f"   - {stop['stop_name']} ({stop['stop_code']})")
        
        # Test 2: Search routes
        print("\n🗺️ Testing route search...")
        routes = db.search_routes(origin="Ahmedabad Central", destination="ISCON Temple")
        print(f"✅ Found {len(routes)} routes")
        for route in routes[:2]:  # Show first 2
            print(f"   - {route['route_name']} (₹{route['base_fare']})")
        
        # Test 3: Check if user operations work (create a test user)
        print("\n👤 Testing user operations...")
        try:
            test_user = db.create_user(
                name="Test User",
                email="test@example.com",
                phone="9999999999",
                password="testpass123"
            )
            print(f"✅ Test user created: {test_user['name']} ({test_user['email']})")
            
            # Test authentication
            auth_user = db.authenticate_user("test@example.com", "testpass123")
            if auth_user:
                print(f"✅ User authentication successful")
            else:
                print("❌ User authentication failed")
                
        except ValueError as e:
            if "already exists" in str(e):
                print("✅ User operations working (user already exists)")
                # Test authentication with existing user
                auth_user = db.authenticate_user("test@example.com", "testpass123")
                if auth_user:
                    print(f"✅ Existing user authentication successful")
            else:
                print(f"❌ User operation error: {e}")
        
        # Test 4: Check for schedules (might not exist yet)
        print("\n🚌 Testing schedule operations...")
        if routes:
            schedules = db.get_route_schedules_with_seats(routes[0]['route_id'], date.today() + timedelta(days=1))
            print(f"✅ Found {len(schedules)} schedules for route")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_streamlit_imports():
    """Test if all required modules can be imported"""
    print("\n📦 Testing module imports...")
    
    modules_to_test = [
        ('streamlit', 'st'),
        ('pandas', 'pd'),
        ('plotly.express', 'px'),
        ('plotly.graph_objects', 'go'),
        ('psycopg2', None),
        ('uuid', None),
        ('datetime', None)
    ]
    
    failed_imports = []
    
    for module_name, alias in modules_to_test:
        try:
            if alias:
                exec(f"import {module_name} as {alias}")
            else:
                exec(f"import {module_name}")
            print(f"✅ {module_name}")
        except ImportError as e:
            print(f"❌ {module_name}: {e}")
            failed_imports.append(module_name)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        return False
    else:
        print("\n✅ All required modules imported successfully")
        return True

def main():
    """Run all tests"""
    print("🧪 Smart Bus System - Workflow Test Suite")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_streamlit_imports()
    
    # Test database
    db_ok = test_database_operations()
    
    print("\n" + "=" * 50)
    print("📋 Test Summary:")
    print(f"✅ Module Imports: {'PASS' if imports_ok else 'FAIL'}")
    print(f"✅ Database Operations: {'PASS' if db_ok else 'FAIL'}")
    
    if imports_ok and db_ok:
        print("\n🎉 All tests passed! System is ready for use.")
        return True
    else:
        print("\n⚠️  Some tests failed. Check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)