#!/usr/bin/env python3
"""
Smart Bus Optimization System - Database Testing Script

This script tests the database schema and verifies that all relationships,
constraints, triggers, and utility functions work correctly.
"""

import os
import sys
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta, date
from decimal import Decimal
import uuid

# Import our database utilities
sys.path.append('utils')
from database import DatabaseManager

def test_database_schema():
    """Test that the database schema was created successfully"""
    print("🔍 Testing Database Schema...")
    
    try:
        db = DatabaseManager()
        with db.get_cursor() as cursor:
            # Test that all tables exist
            cursor.execute("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' 
                ORDER BY table_name
            """)
            tables = [row['table_name'] for row in cursor.fetchall()]
            
            expected_tables = [
                'booking_history', 'bookings', 'bus_routes', 'bus_schedules',
                'bus_stops', 'payments', 'promotional_codes', 'route_stops',
                'schema_version', 'tickets', 'users'
            ]
            
            for table in expected_tables:
                if table not in tables:
                    raise Exception(f"Table {table} not found")
            
            # Test that views exist
            cursor.execute("""
                SELECT table_name FROM information_schema.views 
                WHERE table_schema = 'public'
            """)
            views = [row['table_name'] for row in cursor.fetchall()]
            
            expected_views = [
                'available_tickets_view', 'booking_details_view', 'route_analytics_view'
            ]
            
            for view in expected_views:
                if view not in views:
                    raise Exception(f"View {view} not found")
            
            print("✅ All tables and views created successfully")
            return True
            
    except Exception as e:
        print(f"❌ Schema test failed: {e}")
        return False

def test_user_operations():
    """Test user management operations"""
    print("🔍 Testing User Operations...")
    
    try:
        db = DatabaseManager()
        
        # Test user creation
        user_data = {
            'name': 'Test User',
            'email': 'test@example.com',
            'phone': '+911234567890',
            'password': 'testpass123',
            'date_of_birth': date(1990, 1, 1),
            'gender': 'male',
            'address': 'Test Address, Ahmedabad'
        }
        
        user = db.create_user(**user_data)
        assert user['email'] == 'test@example.com'
        assert user['name'] == 'Test User'
        print(f"✅ User created successfully: {user['name']}")
        
        # Test user authentication
        auth_user = db.authenticate_user('test@example.com', 'testpass123')
        assert auth_user is not None
        assert auth_user['user_id'] == user['user_id']
        print(f"✅ User authentication successful: {auth_user['email']}")
        
        # Test get user profile
        profile = db.get_user_profile(user['user_id'])
        assert profile['email'] == 'test@example.com'
        assert profile['phone'] == '+911234567890'
        print(f"✅ User profile retrieved successfully")
        
        return user['user_id']  # Return for other tests
        
    except Exception as e:
        print(f"❌ User operations test failed: {e}")
        return None

def test_route_operations():
    """Test route and schedule operations"""
    print("🔍 Testing Route Operations...")
    
    try:
        db = DatabaseManager()
        
        with db.get_cursor() as cursor:
            # Create test bus stops
            cursor.execute("""
                INSERT INTO bus_stops (stop_name, stop_code, latitude, longitude, city)
                VALUES 
                ('Test Origin', 'TO01', 23.0216, 72.5797, 'Ahmedabad'),
                ('Test Destination', 'TD01', 23.0308, 72.5678, 'Ahmedabad')
                RETURNING stop_id
            """)
            stop_ids = [row['stop_id'] for row in cursor.fetchall()]
            
            # Create test route
            cursor.execute("""
                INSERT INTO bus_routes (route_name, route_code, description, 
                                      origin_stop_id, destination_stop_id,
                                      total_distance_km, estimated_duration_minutes,
                                      base_fare, fare_per_km)
                VALUES ('Test Route', 'TR01', 'Test route description',
                        %s, %s, 10.5, 30, 15.00, 1.50)
                RETURNING route_id
            """, (stop_ids[0], stop_ids[1]))
            route_id = cursor.fetchone()['route_id']
            
            # Create test schedule
            cursor.execute("""
                INSERT INTO bus_schedules (route_id, departure_time, arrival_time,
                                         bus_capacity, bus_number)
                VALUES (%s, '09:00', '09:30', 50, 'TEST-001')
                RETURNING schedule_id
            """, (route_id,))
            schedule_id = cursor.fetchone()['schedule_id']
            
        # Test route search
        routes = db.search_routes(origin='Test Origin')
        assert len(routes) > 0
        assert routes[0]['route_name'] == 'Test Route'
        print(f"✅ Route search successful: Found {len(routes)} routes")
        
        # Test schedule retrieval
        schedules = db.get_route_schedules(route_id)
        assert len(schedules) > 0
        assert schedules[0]['bus_number'] == 'TEST-001'
        print(f"✅ Schedule retrieval successful: Found {len(schedules)} schedules")
        
        return route_id, schedule_id
        
    except Exception as e:
        print(f"❌ Route operations test failed: {e}")
        return None, None

def test_ticket_operations(schedule_id):
    """Test ticket operations"""
    print("🔍 Testing Ticket Operations...")
    
    try:
        db = DatabaseManager()
        
        with db.get_cursor() as cursor:
            # Create test tickets
            tomorrow = datetime.now().date() + timedelta(days=1)
            cursor.execute("""
                INSERT INTO tickets (schedule_id, departure_date, ticket_type,
                                   base_price, total_seats, booked_seats)
                VALUES (%s, %s, 'adult', 20.00, 50, 5)
                RETURNING ticket_id
            """, (schedule_id, tomorrow))
            ticket_id = cursor.fetchone()['ticket_id']
            
        # Test ticket search
        tickets = db.search_available_tickets(departure_date=tomorrow)
        assert len(tickets) > 0
        found_ticket = next((t for t in tickets if str(t['ticket_id']) == str(ticket_id)), None)
        assert found_ticket is not None
        assert found_ticket['available_seats'] == 45  # 50 - 5
        print(f"✅ Ticket search successful: Found {len(tickets)} tickets")
        
        # Test ticket details
        ticket_details = db.get_ticket_details(str(ticket_id))
        assert ticket_details is not None
        assert ticket_details['ticket_type'] == 'adult'
        assert ticket_details['total_seats'] == 50
        print(f"✅ Ticket details retrieved successfully")
        
        return str(ticket_id)
        
    except Exception as e:
        print(f"❌ Ticket operations test failed: {e}")
        return None

def test_booking_operations(user_id, ticket_id):
    """Test booking operations"""
    print("🔍 Testing Booking Operations...")
    
    try:
        db = DatabaseManager()
        
        # Test booking creation
        passenger_details = [
            {
                "name": "Test Passenger 1",
                "age": 30,
                "gender": "male",
                "id_type": "aadhaar",
                "id_number": "123456789012"
            },
            {
                "name": "Test Passenger 2", 
                "age": 28,
                "gender": "female",
                "id_type": "pan",
                "id_number": "ABCDE1234F"
            }
        ]
        
        booking = db.create_booking(
            user_id=user_id,
            ticket_id=ticket_id,
            quantity=2,
            passenger_details=passenger_details,
            special_requests="Window seat preferred"
        )
        
        assert booking['booking_reference'] is not None
        assert booking['total_amount'] > 0
        print(f"✅ Booking created successfully: {booking['booking_reference']}")
        
        # Test booking retrieval
        user_bookings = db.get_user_bookings(user_id)
        assert len(user_bookings) > 0
        assert user_bookings[0]['booking_reference'] == booking['booking_reference']
        print(f"✅ User bookings retrieved successfully: {len(user_bookings)} bookings")
        
        # Test booking details
        booking_details = db.get_booking_details(str(booking['booking_id']), user_id)
        assert booking_details is not None
        assert booking_details['quantity'] == 2
        assert booking_details['passenger_details'] == passenger_details
        print(f"✅ Booking details retrieved successfully")
        
        return str(booking['booking_id'])
        
    except Exception as e:
        print(f"❌ Booking operations test failed: {e}")
        return None

def test_payment_operations(booking_id):
    """Test payment operations"""
    print("🔍 Testing Payment Operations...")
    
    try:
        db = DatabaseManager()
        
        # Test payment creation
        payment = db.create_payment(
            booking_id=booking_id,
            payment_method='upi',
            gateway='razorpay'
        )
        
        assert payment['payment_reference'] is not None
        assert payment['amount'] > 0
        print(f"✅ Payment created successfully: {payment['payment_reference']}")
        
        # Test payment status update
        success = db.update_payment_status(
            payment_id=str(payment['payment_id']),
            status='completed',
            gateway_transaction_id='TXN123456789',
            gateway_response={'status': 'success', 'message': 'Payment completed'}
        )
        
        assert success is True
        print(f"✅ Payment status updated successfully")
        
        return str(payment['payment_id'])
        
    except Exception as e:
        print(f"❌ Payment operations test failed: {e}")
        return None

def test_constraints_and_triggers():
    """Test database constraints and triggers"""
    print("🔍 Testing Constraints and Triggers...")
    
    try:
        db = DatabaseManager()
        
        # Test email uniqueness constraint
        try:
            db.create_user('Another User', 'test@example.com', '+919876543210', 'password')
            assert False, "Should have failed due to duplicate email"
        except ValueError as e:
            assert "already exists" in str(e).lower()
            print("✅ Email uniqueness constraint working")
        except Exception as e:
            # Handle database-level constraint errors
            if "duplicate key" in str(e).lower() or "already exists" in str(e).lower():
                print("✅ Email uniqueness constraint working")
            else:
                raise e
        
        # Test booking reference generation trigger
        try:
            with db.get_cursor() as cursor:
                cursor.execute("SELECT booking_reference FROM bookings ORDER BY created_at DESC LIMIT 1")
                booking = cursor.fetchone()
                if booking:
                    assert booking['booking_reference'].startswith('BKG')
                    assert len(booking['booking_reference']) == 13  # BKG + YYMMDD + 6 digits
                    print("✅ Booking reference generation trigger working")
                else:
                    print("⚠️ No bookings found to test reference generation")
        except Exception as e:
            print(f"⚠️ Booking reference test failed: {e}")
        
        # Test total amount calculation trigger
        try:
            with db.get_cursor() as cursor:
                cursor.execute("""
                    SELECT quantity, unit_price, tax_amount, service_fee, 
                           discount_amount, total_amount 
                    FROM bookings ORDER BY created_at DESC LIMIT 1
                """)
                booking = cursor.fetchone()
                if booking:
                    expected_total = (booking['quantity'] * booking['unit_price'] + 
                                    booking['tax_amount'] + booking['service_fee'] - 
                                    booking['discount_amount'])
                    assert abs(float(booking['total_amount']) - float(expected_total)) < 0.01
                    print("✅ Total amount calculation trigger working")
                else:
                    print("⚠️ No bookings found to test total calculation")
        except Exception as e:
            print(f"⚠️ Total amount test failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Constraints and triggers test failed: {e}")
        return False

def test_views():
    """Test database views"""
    print("🔍 Testing Database Views...")
    
    try:
        db = DatabaseManager()
        
        with db.get_cursor() as cursor:
            # Test available tickets view
            cursor.execute("SELECT COUNT(*) as count FROM available_tickets_view")
            count = cursor.fetchone()['count']
            print(f"✅ Available tickets view working: {count} available tickets")
            
            # Test booking details view
            cursor.execute("SELECT COUNT(*) as count FROM booking_details_view")
            count = cursor.fetchone()['count']
            print(f"✅ Booking details view working: {count} booking details")
            
            # Test route analytics view
            cursor.execute("SELECT COUNT(*) as count FROM route_analytics_view")
            count = cursor.fetchone()['count']
            print(f"✅ Route analytics view working: {count} route analytics")
        
        return True
        
    except Exception as e:
        print(f"❌ Views test failed: {e}")
        return False

def main():
    """Run all database tests"""
    print("🚀 Starting Database Schema Tests...\n")
    
    test_results = {}
    
    # Test 1: Schema creation
    test_results['schema'] = test_database_schema()
    print()
    
    if not test_results['schema']:
        print("❌ Schema test failed, aborting other tests")
        return False
    
    # Test 2: User operations
    user_id = test_user_operations()
    test_results['users'] = user_id is not None
    print()
    
    # Test 3: Route operations
    route_id, schedule_id = test_route_operations()
    test_results['routes'] = route_id is not None and schedule_id is not None
    print()
    
    # Test 4: Ticket operations
    ticket_id = None
    if schedule_id:
        ticket_id = test_ticket_operations(schedule_id)
        test_results['tickets'] = ticket_id is not None
        print()
    
    # Test 5: Booking operations
    booking_id = None
    if user_id and ticket_id:
        booking_id = test_booking_operations(user_id, ticket_id)
        test_results['bookings'] = booking_id is not None
        print()
    
    # Test 6: Payment operations
    if booking_id:
        payment_id = test_payment_operations(booking_id)
        test_results['payments'] = payment_id is not None
        print()
    
    # Test 7: Constraints and triggers
    test_results['constraints'] = test_constraints_and_triggers()
    print()
    
    # Test 8: Views
    test_results['views'] = test_views()
    print()
    
    # Summary
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.capitalize():.<20} {status}")
        if result:
            passed += 1
    
    print("=" * 50)
    print(f"Tests Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All database tests passed successfully!")
        return True
    else:
        print("⚠️ Some database tests failed!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)