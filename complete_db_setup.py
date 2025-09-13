#!/usr/bin/env python3
"""
Complete database setup for Smart Bus System
Creates all essential tables needed for booking functionality
"""
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, date, timedelta
import uuid

def setup_complete_database():
    """Create all essential tables for the booking system"""
    try:
        database_url = os.getenv('DATABASE_URL')
        conn = psycopg2.connect(database_url)
        conn.autocommit = True
        cursor = conn.cursor()
        
        print("🔧 Setting up complete database schema...")
        
        # Enable extensions
        cursor.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\"")
        print("✅ UUID extension enabled")
        
        # Create bus_schedules table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bus_schedules (
                schedule_id SERIAL PRIMARY KEY,
                route_id INTEGER REFERENCES bus_routes(route_id),
                bus_number VARCHAR(20) NOT NULL,
                bus_type VARCHAR(50) DEFAULT 'standard',
                departure_time TIME NOT NULL,
                arrival_time TIME NOT NULL,
                departure_date DATE DEFAULT CURRENT_DATE,
                estimated_duration_minutes INTEGER,
                total_seats INTEGER DEFAULT 40,
                available_seats INTEGER DEFAULT 40,
                base_price DECIMAL(8, 2),
                schedule_type VARCHAR(20) DEFAULT 'regular',
                status VARCHAR(20) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ bus_schedules table created")
        
        # Create bookings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
                user_id INTEGER REFERENCES users(user_id),
                route_id INTEGER REFERENCES bus_routes(route_id),
                schedule_id INTEGER REFERENCES bus_schedules(schedule_id),
                booking_reference VARCHAR(50) UNIQUE,
                booking_date DATE DEFAULT CURRENT_DATE,
                travel_date DATE NOT NULL,
                passenger_count INTEGER DEFAULT 1,
                total_amount DECIMAL(10, 2) NOT NULL,
                booking_status VARCHAR(20) DEFAULT 'confirmed',
                payment_status VARCHAR(20) DEFAULT 'pending',
                special_requests TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ bookings table created")
        
        # Create tickets table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
                booking_id UUID REFERENCES bookings(booking_id),
                seat_number VARCHAR(10),
                passenger_name VARCHAR(100) NOT NULL,
                passenger_age INTEGER,
                passenger_gender VARCHAR(10),
                passenger_phone VARCHAR(20),
                ticket_price DECIMAL(8, 2) NOT NULL,
                ticket_status VARCHAR(20) DEFAULT 'confirmed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ tickets table created")
        
        # Create payments table (simplified)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
                booking_id UUID REFERENCES bookings(booking_id),
                amount DECIMAL(10, 2) NOT NULL,
                payment_method VARCHAR(50) DEFAULT 'online',
                payment_status VARCHAR(20) DEFAULT 'completed',
                transaction_id VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ payments table created")
        
        # Insert sample schedules
        cursor.execute("""
            INSERT INTO bus_schedules (route_id, bus_number, bus_type, departure_time, arrival_time, departure_date, total_seats, available_seats, base_price)
            VALUES 
                (1, 'GJ01AB1234', 'AC Deluxe', '08:00:00', '08:45:00', CURRENT_DATE + INTERVAL '1 day', 40, 35, 25.00),
                (1, 'GJ01AB5678', 'Standard', '10:30:00', '11:15:00', CURRENT_DATE + INTERVAL '1 day', 40, 28, 20.00),
                (1, 'GJ01AB9012', 'AC Deluxe', '14:00:00', '14:45:00', CURRENT_DATE + INTERVAL '1 day', 40, 32, 25.00),
                (2, 'GJ01CD3456', 'Standard', '09:15:00', '09:50:00', CURRENT_DATE + INTERVAL '1 day', 35, 30, 18.00),
                (2, 'GJ01CD7890', 'AC Standard', '15:30:00', '16:05:00', CURRENT_DATE + INTERVAL '1 day', 35, 25, 22.00)
            ON CONFLICT DO NOTHING
        """)
        print("✅ Sample schedules inserted")
        
        # Add schedules for multiple days
        for i in range(2, 8):  # Add schedules for next 7 days
            cursor.execute(f"""
                INSERT INTO bus_schedules (route_id, bus_number, bus_type, departure_time, arrival_time, departure_date, total_seats, available_seats, base_price)
                VALUES 
                    (1, 'GJ01AB1234', 'AC Deluxe', '08:00:00', '08:45:00', CURRENT_DATE + INTERVAL '{i} days', 40, 35, 25.00),
                    (1, 'GJ01AB5678', 'Standard', '10:30:00', '11:15:00', CURRENT_DATE + INTERVAL '{i} days', 40, 28, 20.00),
                    (2, 'GJ01CD3456', 'Standard', '09:15:00', '09:50:00', CURRENT_DATE + INTERVAL '{i} days', 35, 30, 18.00)
                ON CONFLICT DO NOTHING
            """)
        print("✅ Multi-day schedules added")
        
        cursor.close()
        conn.close()
        
        print("\n🎉 Database setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def test_database_functionality():
    """Test if the database works correctly"""
    try:
        # Import and test the database manager
        import sys
        sys.path.append('utils')
        from database_enhanced import DatabaseManager
        
        db = DatabaseManager()
        
        # Test basic operations
        stops = db.get_all_bus_stops()
        print(f"✅ Found {len(stops)} bus stops")
        
        routes = db.search_routes(origin="Ahmedabad Central", destination="ISCON Temple")
        print(f"✅ Found {len(routes)} routes")
        
        if routes:
            schedules = db.get_route_schedules_with_seats(routes[0]['route_id'], date.today() + timedelta(days=1))
            print(f"✅ Found {len(schedules)} schedules")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Smart Bus System - Complete Database Setup")
    print("=" * 50)
    
    if setup_complete_database():
        print("\n🧪 Testing database functionality...")
        if test_database_functionality():
            print("\n✅ All systems operational! Booking system is ready.")
        else:
            print("\n⚠️ Database setup completed but some functions may not work correctly.")
    else:
        print("\n❌ Database setup failed!")