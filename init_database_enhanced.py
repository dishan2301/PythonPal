#!/usr/bin/env python3
"""
Smart Bus Optimization System - Enhanced Database Initialization Script

This script initializes the PostgreSQL database with the enhanced schema
including seat selection and populates it with realistic sample data.

Usage:
    python init_database_enhanced.py [--reset] [--sample-data] [--verbose]
    
Options:
    --reset      : Drop all existing tables before creating new ones
    --sample-data: Insert comprehensive sample data after schema creation
    --verbose    : Show detailed progress information
"""

import os
import sys
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta, time, date
import random
import argparse
from decimal import Decimal
import uuid

class EnhancedDatabaseInitializer:
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.conn = None
        self.cursor = None
        
        # Get database URL from environment
        self.database_url = os.getenv('DATABASE_URL')
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable not set")
    
    def log(self, message, level="INFO"):
        """Log messages with timestamp"""
        if self.verbose or level == "ERROR":
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] {level}: {message}")
    
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(self.database_url)
            self.conn.autocommit = False
            self.cursor = self.conn.cursor(cursor_factory=RealDictCursor)
            self.log("Connected to database successfully")
            return True
        except Exception as e:
            self.log(f"Failed to connect to database: {e}", "ERROR")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        self.log("Disconnected from database")
    
    def execute_sql_file(self, filename):
        """Execute SQL commands from file"""
        try:
            with open(filename, 'r') as file:
                sql_content = file.read()
            
            # Execute the SQL content
            self.cursor.execute(sql_content)
            self.conn.commit()
            self.log(f"Successfully executed SQL from {filename}")
            return True
        except Exception as e:
            self.conn.rollback()
            self.log(f"Error executing SQL file {filename}: {e}", "ERROR")
            return False
    
    def reset_database(self):
        """Drop all existing tables and data"""
        try:
            self.log("Resetting database - dropping all tables...")
            
            # Drop tables in reverse dependency order
            drop_tables = [
                "booking_history", "promotional_codes", "payments", "seat_assignments",
                "bookings", "tickets", "schedule_seats", "bus_schedules", 
                "route_stops", "bus_routes", "bus_seat_map", "bus_stops", 
                "users", "schema_version"
            ]
            
            for table in drop_tables:
                try:
                    self.cursor.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
                    self.log(f"Dropped table: {table}")
                except Exception as e:
                    self.log(f"Warning: Could not drop table {table}: {e}")
            
            # Drop sequences
            sequences = ["booking_reference_seq", "payment_reference_seq"]
            for seq in sequences:
                try:
                    self.cursor.execute(f"DROP SEQUENCE IF EXISTS {seq} CASCADE")
                    self.log(f"Dropped sequence: {seq}")
                except Exception as e:
                    self.log(f"Warning: Could not drop sequence {seq}: {e}")
            
            # Drop views
            views = ["available_seats_view", "booking_details_view", "route_analytics_view"]
            for view in views:
                try:
                    self.cursor.execute(f"DROP VIEW IF EXISTS {view} CASCADE")
                    self.log(f"Dropped view: {view}")
                except Exception as e:
                    self.log(f"Warning: Could not drop view {view}: {e}")
            
            # Drop functions
            functions = [
                "update_updated_at_column", "generate_booking_reference", 
                "calculate_booking_total", "generate_payment_reference",
                "manage_seat_reservations", "cleanup_expired_seat_locks",
                "audit_seat_assignments", "initialize_schedule_seats",
                "reserve_seats_atomic"
            ]
            for func in functions:
                try:
                    self.cursor.execute(f"DROP FUNCTION IF EXISTS {func}() CASCADE")
                    self.log(f"Dropped function: {func}")
                except Exception as e:
                    self.log(f"Warning: Could not drop function {func}: {e}")
            
            self.conn.commit()
            self.log("Database reset completed")
            return True
            
        except Exception as e:
            self.conn.rollback()
            self.log(f"Error resetting database: {e}", "ERROR")
            return False
    
    def create_enhanced_schema(self):
        """Create enhanced database schema from SQL file"""
        self.log("Creating enhanced database schema...")
        return self.execute_sql_file('database_schema_enhanced.sql')
    
    def insert_enhanced_sample_data(self):
        """Insert comprehensive sample data including seat maps"""
        try:
            self.log("Inserting enhanced sample data...")
            
            # Insert bus seat maps for different bus types
            self._insert_bus_seat_maps()
            
            # Insert sample users with enhanced security
            self._insert_enhanced_sample_users()
            
            # Insert bus stops (Ahmedabad locations)
            self._insert_sample_bus_stops()
            
            # Insert bus routes
            self._insert_sample_bus_routes()
            
            # Insert route stops
            self._insert_sample_route_stops()
            
            # Insert bus schedules with bus types
            self._insert_enhanced_bus_schedules()
            
            # Insert tickets
            self._insert_sample_tickets()
            
            # Initialize seats for schedules
            self._initialize_schedule_seats()
            
            # Insert sample bookings with seat assignments
            self._insert_enhanced_sample_bookings()
            
            # Insert sample payments
            self._insert_sample_payments()
            
            # Insert promotional codes
            self._insert_sample_promo_codes()
            
            self.conn.commit()
            self.log("Enhanced sample data inserted successfully")
            return True
            
        except Exception as e:
            self.conn.rollback()
            self.log(f"Error inserting enhanced sample data: {e}", "ERROR")
            return False
    
    def _insert_bus_seat_maps(self):
        """Insert bus seat maps for different bus types"""
        # Define different bus types and their seat configurations
        bus_configs = [
            {
                'bus_type': 'volvo_45_seater',
                'seats': self._generate_seat_layout(45, 'standard')
            },
            {
                'bus_type': 'ashok_leyland_52_seater', 
                'seats': self._generate_seat_layout(52, 'standard')
            },
            {
                'bus_type': 'mercedes_luxury_40_seater',
                'seats': self._generate_seat_layout(40, 'luxury')
            }
        ]
        
        for config in bus_configs:
            for seat in config['seats']:
                self.cursor.execute("""
                    INSERT INTO bus_seat_map (bus_type, seat_number, seat_class, row_number, 
                                            seat_position, is_accessible)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (config['bus_type'], seat['number'], seat['class'], 
                     seat['row'], seat['position'], seat['accessible']))
        
        self.log("Inserted bus seat maps for multiple bus types")
    
    def _generate_seat_layout(self, total_seats, bus_style):
        """Generate seat layout for a bus"""
        seats = []
        row = 1
        seat_num = 1
        
        # Different layouts based on bus style
        if bus_style == 'luxury':
            seats_per_row = 3  # 1+2 configuration
            class_distribution = {'business': 0.3, 'premium': 0.2, 'economy': 0.5}
        else:
            seats_per_row = 4  # 2+2 configuration  
            class_distribution = {'business': 0.15, 'premium': 0.05, 'economy': 0.8}
        
        positions = ['window', 'aisle'] if seats_per_row == 2 else ['window', 'aisle', 'aisle', 'window']
        if seats_per_row == 3:
            positions = ['window', 'aisle', 'window']
        
        while seat_num <= total_seats:
            for pos_idx in range(min(seats_per_row, total_seats - seat_num + 1)):
                # Determine seat class based on row position
                if row <= 3:  # Front rows - premium
                    seat_class = 'premium' if random.random() < 0.6 else 'business'
                elif row <= 8:  # Middle rows - business
                    seat_class = 'business' if random.random() < 0.4 else 'economy'
                else:  # Back rows - economy
                    seat_class = 'economy'
                
                seat_letter = chr(65 + pos_idx)  # A, B, C, D
                seat_number = f"{row}{seat_letter}"
                
                seats.append({
                    'number': seat_number,
                    'class': seat_class,
                    'row': row,
                    'position': positions[pos_idx],
                    'accessible': (row == 1 and pos_idx == 0)  # First seat accessible
                })
                
                seat_num += 1
                if seat_num > total_seats:
                    break
            
            row += 1
        
        return seats
    
    def _insert_enhanced_sample_users(self):
        """Insert sample users with enhanced password security"""
        # Import enhanced database manager for secure password hashing
        sys.path.append('utils')
        from database_enhanced import DatabaseManager
        db_manager = DatabaseManager()
        
        users_data = [
            ('Ravi Patel', 'ravi.patel@gmail.com', '+919876543210', 'password123', '1985-03-15', 'male'),
            ('Priya Shah', 'priya.shah@yahoo.com', '+919876543211', 'password123', '1990-07-22', 'female'),
            ('Arjun Kumar', 'arjun.k@outlook.com', '+919876543212', 'password123', '1988-11-10', 'male'),
            ('Sneha Joshi', 'sneha.joshi@gmail.com', '+919876543213', 'password123', '1992-01-05', 'female'),
            ('Vikram Singh', 'vikram.singh@hotmail.com', '+919876543214', 'password123', '1983-09-18', 'male'),
            ('Anita Desai', 'anita.desai@gmail.com', '+919876543215', 'password123', '1987-12-03', 'female'),
            ('Rahul Mehta', 'rahul.mehta@rediffmail.com', '+919876543216', 'password123', '1991-04-28', 'male'),
            ('Kavita Sharma', 'kavita.sharma@gmail.com', '+919876543217', 'password123', '1989-08-14', 'female'),
            ('Suresh Gupta', 'suresh.gupta@yahoo.in', '+919876543218', 'password123', '1984-06-07', 'male'),
            ('Deepika Rao', 'deepika.rao@outlook.com', '+919876543219', 'password123', '1993-10-25', 'female')
        ]
        
        for user_data in users_data:
            name, email, phone, password, dob, gender = user_data
            
            # Generate salt and hash password securely
            salt = db_manager._generate_salt()
            password_hash = db_manager._hash_password(password, salt)
            
            self.cursor.execute("""
                INSERT INTO users (name, email, phone, password_hash, salt, date_of_birth, gender, 
                                 city, state, status, email_verified, phone_verified)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'Ahmedabad', 'Gujarat', 'active', TRUE, TRUE)
            """, (name, email, phone, password_hash, salt, dob, gender))
        
        self.log("Inserted enhanced sample users with secure password hashing")
    
    def _insert_sample_bus_stops(self):
        """Insert sample bus stops in Ahmedabad"""
        stops_data = [
            ('Mahatma Gandhi Bridge', 'MGB001', 23.0496, 72.5342, 'Near Gandhi Bridge, Ahmedabad'),
            ('Sardar Vallabhbhai Patel International Airport', 'SVP002', 23.0776, 72.6347, 'Airport Road, Ahmedabad'),
            ('Ahmedabad Railway Station', 'ARS003', 23.0216, 72.5797, 'Railway Station Road, Ahmedabad'),
            ('ISKCON Temple', 'ISK004', 23.0206, 72.5551, 'Satellite Road, Ahmedabad'),
            ('Sabarmati Ashram', 'SAB005', 23.0618, 72.5805, 'Ashram Road, Ahmedabad'),
            ('Law Garden', 'LAW006', 23.0304, 72.5598, 'Law Garden Road, Ahmedabad'),
            ('Vastrapur Lake', 'VST007', 23.0395, 72.5244, 'Vastrapur, Ahmedabad'),
            ('Ahmedabad One Mall', 'AOM008', 23.0668, 72.5283, 'Vastrapur, Ahmedabad'),
            ('Gujarat University', 'GUJ009', 23.0395, 72.5244, 'University Area, Ahmedabad'),
            ('Nehru Bridge', 'NHB010', 23.0225, 72.5714, 'Nehru Bridge, Ahmedabad')
        ]
        
        for stop_data in stops_data:
            self.cursor.execute("""
                INSERT INTO bus_stops (stop_name, stop_code, latitude, longitude, address, city)
                VALUES (%s, %s, %s, %s, %s, 'Ahmedabad')
            """, stop_data)
        
        self.log("Inserted sample bus stops")
    
    def _insert_sample_bus_routes(self):
        """Insert sample bus routes"""
        routes_data = [
            ('Airport Express', 'AE001', 'Direct route from Airport to City Center', 1, 3, 32.5, 45, 'express', 150.00, 4.50),
            ('City Circle', 'CC002', 'Circular route covering major city areas', 4, 6, 28.8, 60, 'regular', 80.00, 3.00),
            ('University Shuttle', 'US003', 'Route connecting universities and colleges', 7, 9, 15.2, 35, 'regular', 60.00, 4.00),
            ('Heritage Route', 'HR004', 'Tourist route covering heritage sites', 5, 1, 22.1, 50, 'regular', 100.00, 4.50),
            ('Shopping Express', 'SE005', 'Route connecting major shopping centers', 8, 10, 18.7, 40, 'express', 90.00, 5.00)
        ]
        
        for route_data in routes_data:
            self.cursor.execute("""
                INSERT INTO bus_routes (route_name, route_code, description, origin_stop_id, 
                                      destination_stop_id, total_distance_km, estimated_duration_minutes,
                                      route_type, base_fare, fare_per_km)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, route_data)
        
        self.log("Inserted sample bus routes")
    
    def _insert_sample_route_stops(self):
        """Insert route stop mappings"""
        # Simple route stop mappings
        route_stops_data = [
            # Airport Express (Route 1): Stops 1, 2, 3
            (1, 1, 1, 0, 0.0, 0.0),
            (1, 2, 2, 20, 15.2, 68.00),
            (1, 3, 3, 45, 32.5, 150.00),
            
            # City Circle (Route 2): Stops 4, 5, 6  
            (2, 4, 1, 0, 0.0, 0.0),
            (2, 5, 2, 30, 14.4, 43.20),
            (2, 6, 3, 60, 28.8, 80.00),
            
            # University Shuttle (Route 3): Stops 7, 8, 9
            (3, 7, 1, 0, 0.0, 0.0),
            (3, 8, 2, 20, 8.1, 32.40),
            (3, 9, 3, 35, 15.2, 60.00),
        ]
        
        for route_stop in route_stops_data:
            self.cursor.execute("""
                INSERT INTO route_stops (route_id, stop_id, stop_sequence, 
                                       estimated_arrival_offset_minutes, distance_from_origin_km, 
                                       fare_from_origin)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, route_stop)
        
        self.log("Inserted route stop mappings")
    
    def _insert_enhanced_bus_schedules(self):
        """Insert bus schedules with bus types"""
        schedules_data = [
            # Route 1 - Airport Express
            (1, '06:00', '06:45', 'AE-001', 'volvo_45_seater', 'Rajesh Kumar', 'Amit Patel'),
            (1, '08:30', '09:15', 'AE-002', 'volvo_45_seater', 'Suresh Shah', 'Ravi Gupta'),
            (1, '12:00', '12:45', 'AE-003', 'mercedes_luxury_40_seater', 'Vikram Singh', 'Kiran Dave'),
            (1, '16:30', '17:15', 'AE-004', 'volvo_45_seater', 'Arjun Mehta', 'Sunil Kumar'),
            (1, '20:00', '20:45', 'AE-005', 'volvo_45_seater', 'Rahul Joshi', 'Deepak Sharma'),
            
            # Route 2 - City Circle
            (2, '07:00', '08:00', 'CC-001', 'ashok_leyland_52_seater', 'Manoj Patel', 'Jatin Shah'),
            (2, '10:00', '11:00', 'CC-002', 'ashok_leyland_52_seater', 'Kiran Kumar', 'Nitin Desai'),
            (2, '14:00', '15:00', 'CC-003', 'ashok_leyland_52_seater', 'Sanjay Gupta', 'Hitesh Modi'),
            (2, '18:00', '19:00', 'CC-004', 'ashok_leyland_52_seater', 'Ankit Sharma', 'Mahesh Rao'),
            
            # Route 3 - University Shuttle  
            (3, '08:00', '08:35', 'US-001', 'ashok_leyland_52_seater', 'Pradeep Jain', 'Ritesh Shah'),
            (3, '13:00', '13:35', 'US-002', 'ashok_leyland_52_seater', 'Ravi Kumar', 'Yogesh Patel'),
            (3, '17:30', '18:05', 'US-003', 'ashok_leyland_52_seater', 'Amit Desai', 'Kishore Modi'),
        ]
        
        for schedule_data in schedules_data:
            self.cursor.execute("""
                INSERT INTO bus_schedules (route_id, departure_time, arrival_time, bus_number, 
                                         bus_type, driver_name, conductor_name)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, schedule_data)
        
        self.log("Inserted enhanced bus schedules")
    
    def _insert_sample_tickets(self):
        """Insert sample tickets"""
        # Get schedules
        self.cursor.execute("SELECT schedule_id FROM bus_schedules")
        schedules = [row['schedule_id'] for row in self.cursor.fetchall()]
        
        # Create tickets for next 7 days
        for schedule_id in schedules:
            for days_ahead in range(7):
                departure_date = datetime.now().date() + timedelta(days=days_ahead)
                
                # Create different ticket types
                ticket_types = [
                    ('adult', 100.00, 0),
                    ('child', 100.00, 50),  # 50% discount for children
                    ('senior', 100.00, 25), # 25% discount for seniors
                ]
                
                for ticket_type, base_price, discount in ticket_types:
                    self.cursor.execute("""
                        INSERT INTO tickets (schedule_id, departure_date, ticket_type, 
                                           base_price, discount_percent)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (schedule_id, departure_date, ticket_type, base_price, discount))
        
        self.log("Inserted sample tickets")
    
    def _initialize_schedule_seats(self):
        """Initialize seats for all schedules"""
        self.cursor.execute("""
            SELECT DISTINCT s.schedule_id, t.departure_date 
            FROM bus_schedules s
            JOIN tickets t ON s.schedule_id = t.schedule_id
        """)
        
        schedule_dates = self.cursor.fetchall()
        
        for schedule_date in schedule_dates:
            try:
                self.cursor.execute("""
                    SELECT initialize_schedule_seats(%s, %s, %s)
                """, (schedule_date['schedule_id'], schedule_date['departure_date'], 500.00))
                
                result = self.cursor.fetchone()
                seat_count = result[0] if result else 0
                
                if seat_count > 0:
                    self.log(f"Initialized {seat_count} seats for schedule {schedule_date['schedule_id']} on {schedule_date['departure_date']}")
                    
            except Exception as e:
                self.log(f"Warning: Could not initialize seats for schedule {schedule_date['schedule_id']}: {e}")
        
        self.log("Completed seat initialization for all schedules")
    
    def _insert_enhanced_sample_bookings(self):
        """Insert sample bookings with seat assignments"""
        # Get available tickets and users
        self.cursor.execute("""
            SELECT t.ticket_id, t.schedule_id, t.departure_date, t.final_price, u.user_id
            FROM tickets t
            CROSS JOIN users u
            WHERE t.ticket_type = 'adult' 
                AND t.departure_date >= CURRENT_DATE
            LIMIT 10
        """)
        
        booking_data = self.cursor.fetchall()
        
        for booking in booking_data:
            try:
                # Get available seats for this schedule/date
                self.cursor.execute("""
                    SELECT seat_number FROM schedule_seats 
                    WHERE schedule_id = %s AND departure_date = %s AND status = 'available'
                    LIMIT 2
                """, (booking['schedule_id'], booking['departure_date']))
                
                available_seats = [row['seat_number'] for row in self.cursor.fetchall()]
                
                if len(available_seats) >= 1:
                    # Create booking with seat assignment
                    passenger_details = [
                        {
                            'name': 'John Doe',
                            'age': 30,
                            'gender': 'male'
                        }
                    ]
                    
                    # Use enhanced database manager to create booking
                    sys.path.append('utils')
                    from database_enhanced import DatabaseManager
                    db_manager = DatabaseManager()
                    
                    booking_result = db_manager.create_booking_with_seats(
                        user_id=booking['user_id'],
                        ticket_id=str(booking['ticket_id']),
                        seat_numbers=[available_seats[0]],
                        passenger_details=passenger_details,
                        special_requests="Sample booking"
                    )
                    
                    self.log(f"Created sample booking: {booking_result['booking_reference']}")
                    
            except Exception as e:
                self.log(f"Warning: Could not create sample booking: {e}")
        
        self.log("Inserted enhanced sample bookings")
    
    def _insert_sample_payments(self):
        """Insert sample payments for bookings"""
        # Get confirmed bookings
        self.cursor.execute("""
            SELECT booking_id, total_amount FROM bookings 
            WHERE status = 'confirmed'
        """)
        
        bookings = self.cursor.fetchall()
        
        for booking in bookings:
            try:
                self.cursor.execute("""
                    INSERT INTO payments (booking_id, amount, payment_method, status)
                    VALUES (%s, %s, 'upi', 'completed')
                """, (booking['booking_id'], booking['total_amount']))
                
            except Exception as e:
                self.log(f"Warning: Could not create payment for booking {booking['booking_id']}: {e}")
        
        self.log("Inserted sample payments")
    
    def _insert_sample_promo_codes(self):
        """Insert sample promotional codes"""
        promo_codes = [
            ('WELCOME10', 'Welcome discount for new users', 'percentage', 10.0, 100.0, 50.0, 100, 0),
            ('STUDENT25', 'Student discount', 'percentage', 25.0, 50.0, 100.0, 500, 0),
            ('EARLYBIRD', 'Early bird discount', 'fixed_amount', 20.0, 200.0, None, 200, 0),
            ('FAMILY50', 'Family booking discount', 'fixed_amount', 50.0, 500.0, None, 50, 0),
        ]
        
        today = datetime.now().date()
        
        for promo_data in promo_codes:
            code, desc, disc_type, disc_value, min_amount, max_discount, usage_limit, used_count = promo_data
            
            self.cursor.execute("""
                INSERT INTO promotional_codes (code, description, discount_type, discount_value,
                                             min_booking_amount, max_discount_amount, usage_limit,
                                             used_count, valid_from, valid_to)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (code, desc, disc_type, disc_value, min_amount, max_discount, usage_limit,
                 used_count, today, today + timedelta(days=90)))
        
        self.log("Inserted sample promotional codes")

def main():
    parser = argparse.ArgumentParser(description='Initialize enhanced database schema')
    parser.add_argument('--reset', action='store_true', help='Reset database before initialization')
    parser.add_argument('--sample-data', action='store_true', help='Insert sample data')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    initializer = EnhancedDatabaseInitializer(verbose=args.verbose)
    
    try:
        if not initializer.connect():
            return 1
        
        if args.reset:
            if not initializer.reset_database():
                return 1
        
        # Create enhanced schema
        if not initializer.create_enhanced_schema():
            return 1
        
        if args.sample_data:
            if not initializer.insert_enhanced_sample_data():
                return 1
        
        print("✅ Enhanced database initialization completed successfully!")
        return 0
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return 1
    finally:
        initializer.disconnect()

if __name__ == "__main__":
    sys.exit(main())