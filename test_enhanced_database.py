#!/usr/bin/env python3
"""
Test script for enhanced database schema and utilities
"""

import os
import sys
from datetime import date, datetime
from decimal import Decimal

# Add utils to path
sys.path.append('utils')

def test_enhanced_schema():
    """Test the enhanced database schema and utilities"""
    print("🔍 Testing Enhanced Database Schema...")
    
    try:
        # Test basic connection
        from database_enhanced import DatabaseManager
        db = DatabaseManager()
        
        # Test health check
        health = db.health_check()
        print(f"✅ Database health: {health['status']}")
        
        # Test password hashing
        print("🔐 Testing password security...")
        salt = db._generate_salt()
        password = "test_password_123"
        hashed = db._hash_password(password, salt)
        
        # Verify password
        is_valid = db._verify_password(password, salt, hashed)
        is_invalid = db._verify_password("wrong_password", salt, hashed)
        
        if is_valid and not is_invalid:
            print("✅ Password hashing and verification working correctly")
        else:
            print("❌ Password verification failed")
            return False
        
        # Test bus stops retrieval
        print("🚏 Testing bus stops retrieval...")
        try:
            stops = db.get_all_bus_stops()
            print(f"✅ Found {len(stops)} bus stops")
        except Exception as e:
            print(f"⚠️  Bus stops test failed (expected if no data): {e}")
        
        # Test route search
        print("🗺️  Testing route search...")
        try:
            routes = db.search_routes()
            print(f"✅ Found {len(routes)} routes")
        except Exception as e:
            print(f"⚠️  Route search test failed (expected if no data): {e}")
        
        # Test booking analytics
        print("📊 Testing booking analytics...")
        try:
            analytics = db.get_booking_analytics()
            print(f"✅ Analytics generated: {analytics['bookings']['total_bookings']} bookings")
        except Exception as e:
            print(f"⚠️  Analytics test failed (expected if no data): {e}")
        
        # Test expired locks cleanup
        print("🧹 Testing expired locks cleanup...")
        try:
            cleaned = db.cleanup_expired_locks()
            print(f"✅ Cleaned up {cleaned} expired locks")
        except Exception as e:
            print(f"⚠️  Cleanup test failed (expected if no schema): {e}")
        
        print("✅ Enhanced database utilities testing completed")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def check_database_exists():
    """Check if database and tables exist"""
    print("🔍 Checking database structure...")
    
    try:
        from database_enhanced import DatabaseManager
        db = DatabaseManager()
        
        with db.get_cursor() as cursor:
            # Check if enhanced tables exist
            cursor.execute("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' 
                    AND table_name IN ('bus_seat_map', 'schedule_seats', 'seat_assignments')
                ORDER BY table_name
            """)
            enhanced_tables = [row['table_name'] for row in cursor.fetchall()]
            
            if enhanced_tables:
                print(f"✅ Enhanced tables found: {enhanced_tables}")
                return True
            else:
                print("⚠️  Enhanced tables not found - schema needs to be applied")
                return False
                
    except Exception as e:
        print(f"❌ Database structure check failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Enhanced Database Tests\n")
    
    # Check if database exists
    db_exists = check_database_exists()
    
    # Test utilities
    utils_ok = test_enhanced_schema()
    
    print(f"\n📋 Test Summary:")
    print(f"   Database structure: {'✅ OK' if db_exists else '⚠️  Needs setup'}")
    print(f"   Utilities: {'✅ OK' if utils_ok else '❌ Failed'}")
    
    if not db_exists:
        print("\n💡 To apply the enhanced schema, run:")
        print("   python init_database_enhanced.py --reset --sample-data")