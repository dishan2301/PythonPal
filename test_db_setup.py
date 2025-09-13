#!/usr/bin/env python3
"""
Quick database setup test script
"""
import os
import psycopg2
from psycopg2.extras import RealDictCursor

def test_database_connection():
    """Test basic database connectivity"""
    try:
        database_url = os.getenv('DATABASE_URL')
        if not database_url:
            print("❌ DATABASE_URL environment variable not set")
            return False
        
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Test basic query
        cursor.execute("SELECT version()")
        version = cursor.fetchone()
        print(f"✅ Database connection successful: {version['version'][:50]}...")
        
        # Check if tables exist
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        
        if tables:
            print(f"✅ Found {len(tables)} existing tables:")
            for table in tables:
                print(f"   - {table['table_name']}")
        else:
            print("⚠️  No tables found in database")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def create_basic_schema():
    """Create basic tables if they don't exist"""
    try:
        database_url = os.getenv('DATABASE_URL')
        conn = psycopg2.connect(database_url)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Enable UUID extension
        cursor.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\"")
        print("✅ UUID extension enabled")
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                phone VARCHAR(20) UNIQUE NOT NULL,
                password_hash VARCHAR(256) NOT NULL,
                salt VARCHAR(32) NOT NULL,
                status VARCHAR(20) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login_at TIMESTAMP
            )
        """)
        
        # Create bus_stops table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bus_stops (
                stop_id SERIAL PRIMARY KEY,
                stop_name VARCHAR(100) NOT NULL UNIQUE,
                stop_code VARCHAR(20) UNIQUE,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                address TEXT,
                city VARCHAR(50) DEFAULT 'Ahmedabad',
                state VARCHAR(50) DEFAULT 'Gujarat',
                facilities JSONB DEFAULT '[]',
                status VARCHAR(20) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create bus_routes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bus_routes (
                route_id SERIAL PRIMARY KEY,
                route_name VARCHAR(200) NOT NULL,
                route_code VARCHAR(20) UNIQUE NOT NULL,
                origin_stop_id INTEGER REFERENCES bus_stops(stop_id),
                destination_stop_id INTEGER REFERENCES bus_stops(stop_id),
                total_distance_km DECIMAL(6, 2),
                estimated_duration_minutes INTEGER,
                base_fare DECIMAL(8, 2) NOT NULL,
                status VARCHAR(20) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        print("✅ Basic schema created successfully")
        
        # Insert some test data
        cursor.execute("""
            INSERT INTO bus_stops (stop_name, stop_code, address) 
            VALUES 
                ('Ahmedabad Central', 'AMD001', 'Railway Station Road'),
                ('ISCON Temple', 'AMD002', 'Jodhpur Cross Roads'),
                ('Maninagar', 'AMD003', 'Maninagar East')
            ON CONFLICT (stop_name) DO NOTHING
        """)
        
        cursor.execute("""
            INSERT INTO bus_routes (route_name, route_code, origin_stop_id, destination_stop_id, total_distance_km, estimated_duration_minutes, base_fare)
            VALUES 
                ('Central to ISCON Express', 'RT001', 1, 2, 15.5, 45, 25.00),
                ('ISCON to Maninagar Local', 'RT002', 2, 3, 12.0, 35, 20.00)
            ON CONFLICT (route_code) DO NOTHING
        """)
        
        print("✅ Test data inserted")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Schema creation failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Database Setup...")
    
    if test_database_connection():
        print("\n🔧 Creating basic schema...")
        if create_basic_schema():
            print("\n✅ Database setup completed successfully!")
        else:
            print("\n❌ Database setup failed!")
    else:
        print("\n❌ Cannot proceed without database connection!")