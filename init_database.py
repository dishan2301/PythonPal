#!/usr/bin/env python3
"""
Smart Bus Optimization System - Database Initialization Script

This script initializes the PostgreSQL database with the complete schema
and populates it with realistic sample data for testing and demonstration.

Usage:
    python init_database.py [--reset] [--sample-data]
    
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
from datetime import datetime, timedelta, time
import random
import argparse
from decimal import Decimal
import uuid

class DatabaseInitializer:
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
                "booking_history", "promotional_codes", "payments", "bookings",
                "tickets", "bus_schedules", "route_stops", "bus_routes", 
                "bus_stops", "users", "schema_version"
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
            views = ["available_tickets_view", "booking_details_view", "route_analytics_view"]
            for view in views:
                try:
                    self.cursor.execute(f"DROP VIEW IF EXISTS {view} CASCADE")
                    self.log(f"Dropped view: {view}")
                except Exception as e:
                    self.log(f"Warning: Could not drop view {view}: {e}")
            
            self.conn.commit()
            self.log("Database reset completed")
            return True
            
        except Exception as e:
            self.conn.rollback()
            self.log(f"Error resetting database: {e}", "ERROR")
            return False
    
    def create_schema(self):
        """Create database schema from SQL file"""
        self.log("Creating database schema...")
        return self.execute_sql_file('database_schema.sql')
    
    def insert_sample_data(self):
        """Insert comprehensive sample data"""
        try:
            self.log("Inserting sample data...")
            
            # Insert sample users
            self._insert_sample_users()
            
            # Insert bus stops (Ahmedabad locations)
            self._insert_sample_bus_stops()
            
            # Insert bus routes
            self._insert_sample_bus_routes()
            
            # Insert route stops
            self._insert_sample_route_stops()
            
            # Insert bus schedules
            self._insert_sample_bus_schedules()
            
            # Insert tickets
            self._insert_sample_tickets()
            
            # Insert sample bookings
            self._insert_sample_bookings()
            
            # Insert sample payments
            self._insert_sample_payments()
            
            # Insert promotional codes
            self._insert_sample_promo_codes()
            
            self.conn.commit()
            self.log("Sample data inserted successfully")
            return True
            
        except Exception as e:
            self.conn.rollback()
            self.log(f"Error inserting sample data: {e}", "ERROR")
            return False
    
    def _insert_sample_users(self):
        """Insert sample users"""
        users_data = [
            ('Ravi Patel', 'ravi.patel@gmail.com', '+919876543210', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1985-03-15', 'male'),
            ('Priya Shah', 'priya.shah@yahoo.com', '+919876543211', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1990-07-22', 'female'),
            ('Arjun Kumar', 'arjun.k@outlook.com', '+919876543212', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1988-11-10', 'male'),
            ('Sneha Joshi', 'sneha.joshi@gmail.com', '+919876543213', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1992-01-05', 'female'),
            ('Vikram Singh', 'vikram.singh@hotmail.com', '+919876543214', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1983-09-18', 'male'),
            ('Anita Desai', 'anita.desai@gmail.com', '+919876543215', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1987-12-03', 'female'),
            ('Rahul Mehta', 'rahul.mehta@rediffmail.com', '+919876543216', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1991-04-28', 'male'),
            ('Kavita Sharma', 'kavita.sharma@gmail.com', '+919876543217', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1989-08-14', 'female'),
            ('Suresh Gupta', 'suresh.gupta@yahoo.in', '+919876543218', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1984-06-07', 'male'),
            ('Deepika Rao', 'deepika.rao@outlook.com', '+919876543219', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprH/8B28u', '1993-10-25', 'female')
        ]
        
        for user_data in users_data:
            self.cursor.execute("""
                INSERT INTO users (name, email, phone, password_hash, date_of_birth, gender, 
                                 city, state, status, email_verified, phone_verified)
                VALUES (%s, %s, %s, %s, %s, %s, 'Ahmedabad', 'Gujarat', 'active', TRUE, TRUE)
            """, user_data)
        
        self.log("Inserted 10 sample users")
    
    def _insert_sample_bus_stops(self):
        """Insert bus stops around Ahmedabad"""
        bus_stops_data = [
            ('Ahmedabad Railway Station', 'AHMD01', 23.0216, 72.5797, 'Railway Station Road, Kalupur, Ahmedabad'),
            ('Ellis Bridge', 'AHMD02', 23.0308, 72.5678, 'Ellis Bridge, Ahmedabad'),
            ('Paldi Bus Stop', 'AHMD03', 23.0181, 72.5642, 'Paldi, Ahmedabad'),
            ('Navrangpura', 'AHMD04', 23.0369, 72.5619, 'Navrangpura, Ahmedabad'),
            ('Vastrapur', 'AHMD05', 23.0395, 72.5240, 'Vastrapur, Ahmedabad'),
            ('Satellite', 'AHMD06', 23.0261, 72.5081, 'Satellite Road, Ahmedabad'),
            ('Maninagar', 'AHMD07', 23.0074, 72.6040, 'Maninagar, Ahmedabad'),
            ('Kankaria', 'AHMD08', 23.0080, 72.5946, 'Kankaria Lake Road, Ahmedabad'),
            ('Iscon Circle', 'AHMD09', 23.0267, 72.5089, 'S.G. Road, Ahmedabad'),
            ('Thaltej', 'AHMD10', 23.0544, 72.5081, 'Thaltej, Ahmedabad'),
            ('Bodakdev', 'AHMD11', 23.0544, 72.5081, 'Bodakdev, Ahmedabad'),
            ('Shyamal', 'AHMD12', 23.0267, 72.5089, 'Shyamal Cross Roads, Ahmedabad'),
            ('Prahlad Nagar', 'AHMD13', 23.0267, 72.5089, 'Prahlad Nagar, Ahmedabad'),
            ('Ghatlodia', 'AHMD14', 23.0651, 72.5081, 'Ghatlodia, Ahmedabad'),
            ('Sabarmati', 'AHMD15', 23.0651, 72.5847, 'Sabarmati, Ahmedabad'),
            ('Ashram Road', 'AHMD16', 23.0181, 72.5642, 'Ashram Road, Ahmedabad'),
            ('C.G. Road', 'AHMD17', 23.0308, 72.5678, 'C.G. Road, Ahmedabad'),
            ('Law Garden', 'AHMD18', 23.0308, 72.5678, 'Law Garden, Ahmedabad'),
            ('Stadium', 'AHMD19', 23.0308, 72.5678, 'Stadium Road, Ahmedabad'),
            ('Nehru Bridge', 'AHMD20', 23.0216, 72.5797, 'Nehru Bridge, Ahmedabad')
        ]
        
        for stop_data in bus_stops_data:
            facilities = {
                "shelter": True,
                "seating": True,
                "ticket_booth": random.choice([True, False]),
                "restroom": random.choice([True, False]),
                "parking": random.choice([True, False])
            }
            
            self.cursor.execute("""
                INSERT INTO bus_stops (stop_name, stop_code, latitude, longitude, address, city, facilities)
                VALUES (%s, %s, %s, %s, %s, 'Ahmedabad', %s)
            """, (*stop_data, json.dumps(facilities)))
        
        self.log("Inserted 20 sample bus stops")
    
    def _insert_sample_bus_routes(self):
        """Insert bus routes matching the existing system"""
        routes_data = [
            ('Route A', 'RTA', 'Main corridor route connecting Railway Station to Satellite', 1, 6, 15.2, 45, 'regular', 12.00, 0.80),
            ('Route B', 'RTB', 'Express route via Ellis Bridge and Navrangpura', 2, 10, 18.7, 55, 'express', 15.00, 0.85),
            ('Route C', 'RTC', 'Circular route covering Paldi and Maninagar areas', 3, 8, 12.8, 40, 'regular', 10.00, 0.78),
            ('Route D', 'RTD', 'Limited stops route for faster commute', 4, 11, 16.5, 35, 'limited', 18.00, 1.10),
            ('Route E', 'RTE', 'Local route connecting residential areas', 5, 9, 11.3, 50, 'regular', 8.00, 0.70)
        ]
        
        for route_data in routes_data:
            self.cursor.execute("""
                INSERT INTO bus_routes (route_name, route_code, description, origin_stop_id, 
                                      destination_stop_id, total_distance_km, estimated_duration_minutes,
                                      route_type, base_fare, fare_per_km)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, route_data)
        
        self.log("Inserted 5 sample bus routes")
    
    def _insert_sample_route_stops(self):
        """Insert route stops with sequences"""
        route_stops_data = [
            # Route A (Railway Station to Satellite)
            (1, 1, 1, 0, 0.0, 0.00),      # Railway Station (start)
            (1, 2, 2, 8, 3.2, 2.56),      # Ellis Bridge
            (1, 3, 3, 15, 6.5, 5.20),     # Paldi
            (1, 4, 4, 25, 10.1, 8.08),    # Navrangpura
            (1, 5, 5, 35, 13.8, 11.04),   # Vastrapur
            (1, 6, 6, 45, 15.2, 12.16),   # Satellite (end)
            
            # Route B (Ellis Bridge to Thaltej)
            (2, 2, 1, 0, 0.0, 0.00),      # Ellis Bridge (start)
            (2, 4, 2, 12, 4.2, 3.57),     # Navrangpura
            (2, 9, 3, 22, 8.1, 6.89),     # Iscon Circle
            (2, 10, 4, 35, 12.5, 10.63),  # Thaltej (end)
            
            # Route C (Paldi to Kankaria)
            (3, 3, 1, 0, 0.0, 0.00),      # Paldi (start)
            (3, 7, 2, 18, 6.4, 4.99),     # Maninagar
            (3, 8, 3, 28, 9.8, 7.64),     # Kankaria (end)
            
            # Route D (Navrangpura to Bodakdev)
            (4, 4, 1, 0, 0.0, 0.00),      # Navrangpura (start)
            (4, 11, 2, 25, 12.2, 13.42),  # Bodakdev (end)
            
            # Route E (Vastrapur to Shyamal)
            (5, 5, 1, 0, 0.0, 0.00),      # Vastrapur (start)
            (5, 12, 2, 30, 8.5, 5.95),    # Shyamal (end)
        ]
        
        for route_stop_data in route_stops_data:
            self.cursor.execute("""
                INSERT INTO route_stops (route_id, stop_id, stop_sequence, 
                                       estimated_arrival_offset_minutes, distance_from_origin_km, fare_from_origin)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, route_stop_data)
        
        self.log("Inserted route stops for all routes")
    
    def _insert_sample_bus_schedules(self):
        """Insert bus schedules for different times of day"""
        schedules_data = []
        
        # Define schedule patterns for each route
        route_schedules = {
            1: [  # Route A - frequent service
                (time(6, 0), time(6, 45), 45, 'regular'),
                (time(7, 0), time(7, 45), 50, 'peak'),
                (time(8, 0), time(8, 45), 50, 'peak'),
                (time(9, 0), time(9, 45), 45, 'regular'),
                (time(17, 0), time(17, 45), 50, 'peak'),
                (time(18, 0), time(18, 45), 50, 'peak'),
                (time(19, 0), time(19, 45), 45, 'regular'),
            ],
            2: [  # Route B - express service
                (time(6, 30), time(7, 25), 48, 'regular'),
                (time(8, 30), time(9, 25), 48, 'peak'),
                (time(17, 30), time(18, 25), 48, 'peak'),
                (time(20, 0), time(20, 55), 48, 'regular'),
            ],
            3: [  # Route C - regular service
                (time(7, 0), time(7, 40), 42, 'regular'),
                (time(12, 0), time(12, 40), 42, 'regular'),
                (time(18, 0), time(18, 40), 42, 'regular'),
            ],
            4: [  # Route D - limited service
                (time(8, 0), time(8, 35), 40, 'peak'),
                (time(18, 0), time(18, 35), 40, 'peak'),
            ],
            5: [  # Route E - local service
                (time(7, 30), time(8, 20), 38, 'regular'),
                (time(16, 30), time(17, 20), 38, 'regular'),
            ]
        }
        
        for route_id, schedule_list in route_schedules.items():
            for departure_time, arrival_time, capacity, schedule_type in schedule_list:
                bus_number = f"GJ01-{route_id}{random.randint(100, 999)}"
                driver_names = ['Ravi Driver', 'Suresh Driver', 'Kiran Driver', 'Ashok Driver', 'Vijay Driver']
                
                self.cursor.execute("""
                    INSERT INTO bus_schedules (route_id, departure_time, arrival_time, 
                                             bus_capacity, bus_number, driver_name, schedule_type)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (route_id, departure_time, arrival_time, capacity, 
                     bus_number, random.choice(driver_names), schedule_type))
        
        self.log("Inserted bus schedules for all routes")
    
    def _insert_sample_tickets(self):
        """Insert tickets for the next 30 days"""
        # Get all schedules
        self.cursor.execute("SELECT schedule_id, bus_capacity FROM bus_schedules")
        schedules = self.cursor.fetchall()
        
        # Create tickets for next 30 days
        start_date = datetime.now().date()
        
        for days_ahead in range(30):
            ticket_date = start_date + timedelta(days=days_ahead)
            
            for schedule in schedules:
                schedule_id = schedule['schedule_id']
                capacity = schedule['bus_capacity']
                
                # Different ticket types with different pricing
                ticket_types = [
                    ('adult', 1.0, 0),
                    ('child', 0.5, 50),
                    ('senior', 0.7, 30),
                    ('student', 0.6, 40),
                ]
                
                for ticket_type, price_multiplier, discount_percent in ticket_types:
                    # Calculate base price (varies by day and demand)
                    base_price = random.uniform(8.0, 25.0) * price_multiplier
                    
                    # Determine seats allocation
                    if ticket_type == 'adult':
                        total_seats = capacity
                        booked_seats = random.randint(0, min(capacity, 35))
                    else:
                        total_seats = max(1, capacity // 4)  # Limited seats for special categories
                        booked_seats = random.randint(0, min(total_seats, 5))
                    
                    self.cursor.execute("""
                        INSERT INTO tickets (schedule_id, departure_date, ticket_type, 
                                           base_price, discount_percent, total_seats, booked_seats)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (schedule_id, ticket_date, ticket_type, 
                         round(base_price, 2), discount_percent, total_seats, booked_seats))
        
        self.log("Inserted tickets for next 30 days")
    
    def _insert_sample_bookings(self):
        """Insert sample bookings with realistic data"""
        # Get some users and available tickets
        self.cursor.execute("SELECT user_id FROM users LIMIT 8")
        users = self.cursor.fetchall()
        
        self.cursor.execute("""
            SELECT ticket_id, final_price FROM tickets 
            WHERE departure_date >= CURRENT_DATE 
            AND available_seats > 0 
            ORDER BY RANDOM() 
            LIMIT 20
        """)
        tickets = self.cursor.fetchall()
        
        booking_statuses = ['confirmed', 'completed', 'pending', 'cancelled']
        booking_sources = ['web', 'mobile', 'api']
        
        for i, ticket in enumerate(tickets[:15]):  # Create 15 sample bookings
            user = random.choice(users)
            quantity = random.randint(1, 3)
            
            # Passenger details
            passenger_details = []
            for j in range(quantity):
                passenger_details.append({
                    "name": f"Passenger {j+1}",
                    "age": random.randint(18, 65),
                    "gender": random.choice(["male", "female"]),
                    "id_type": random.choice(["aadhaar", "pan", "driving_license"]),
                    "id_number": f"ID{random.randint(100000000000, 999999999999)}"
                })
            
            status = random.choice(booking_statuses)
            booking_date = datetime.now() - timedelta(days=random.randint(0, 15))
            
            self.cursor.execute("""
                INSERT INTO bookings (user_id, ticket_id, quantity, unit_price, 
                                    passenger_details, booking_source, status, booking_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (user['user_id'], ticket['ticket_id'], quantity, 
                 ticket['final_price'], json.dumps(passenger_details), 
                 random.choice(booking_sources), status, booking_date))
        
        self.log("Inserted 15 sample bookings")
    
    def _insert_sample_payments(self):
        """Insert sample payments for bookings"""
        # Get confirmed bookings
        self.cursor.execute("""
            SELECT booking_id, total_amount FROM bookings 
            WHERE status IN ('confirmed', 'completed')
        """)
        bookings = self.cursor.fetchall()
        
        payment_methods = ['upi', 'credit_card', 'debit_card', 'net_banking', 'wallet']
        payment_statuses = ['completed', 'processing', 'failed']
        gateways = ['razorpay', 'paytm', 'phonepe', 'gpay']
        
        for booking in bookings:
            status = random.choice(payment_statuses)
            method = random.choice(payment_methods)
            gateway = random.choice(gateways)
            
            gateway_response = {
                "gateway_transaction_id": f"TXN{random.randint(1000000000, 9999999999)}",
                "status": status,
                "message": "Payment successful" if status == 'completed' else "Payment processing"
            }
            
            payment_date = datetime.now() - timedelta(days=random.randint(0, 10))
            
            self.cursor.execute("""
                INSERT INTO payments (booking_id, amount, payment_method, payment_gateway,
                                    gateway_transaction_id, gateway_response, status, payment_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (booking['booking_id'], booking['total_amount'], method, gateway,
                 gateway_response['gateway_transaction_id'], json.dumps(gateway_response),
                 status, payment_date))
        
        self.log("Inserted sample payments for confirmed bookings")
    
    def _insert_sample_promo_codes(self):
        """Insert sample promotional codes"""
        promo_codes = [
            ('WELCOME10', 'Welcome discount for new users', 'percentage', 10.0, 50.0, None, 100, 
             datetime.now().date(), datetime.now().date() + timedelta(days=30)),
            ('STUDENT20', 'Student discount', 'percentage', 20.0, 30.0, 200.0, 500,
             datetime.now().date(), datetime.now().date() + timedelta(days=60)),
            ('FLAT50', 'Flat 50 rupees off', 'fixed_amount', 50.0, 100.0, None, 200,
             datetime.now().date(), datetime.now().date() + timedelta(days=15)),
            ('WEEKEND15', 'Weekend special offer', 'percentage', 15.0, 25.0, 100.0, 300,
             datetime.now().date(), datetime.now().date() + timedelta(days=45)),
        ]
        
        for promo_data in promo_codes:
            self.cursor.execute("""
                INSERT INTO promotional_codes (code, description, discount_type, discount_value,
                                             minimum_amount, maximum_discount, usage_limit,
                                             valid_from, valid_to)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, promo_data)
        
        self.log("Inserted 4 sample promotional codes")


def main():
    """Main function to handle command line arguments and initialize database"""
    parser = argparse.ArgumentParser(description='Initialize Smart Bus System Database')
    parser.add_argument('--reset', action='store_true', 
                       help='Drop all existing tables before creating new ones')
    parser.add_argument('--sample-data', action='store_true',
                       help='Insert comprehensive sample data after schema creation')
    parser.add_argument('--verbose', action='store_true',
                       help='Show detailed progress information')
    
    args = parser.parse_args()
    
    # Initialize the database
    initializer = DatabaseInitializer(verbose=args.verbose)
    
    try:
        # Connect to database
        if not initializer.connect():
            sys.exit(1)
        
        # Reset database if requested
        if args.reset:
            if not initializer.reset_database():
                sys.exit(1)
        
        # Create schema
        if not initializer.create_schema():
            sys.exit(1)
        
        # Insert sample data if requested
        if args.sample_data:
            if not initializer.insert_sample_data():
                sys.exit(1)
        
        print("✅ Database initialization completed successfully!")
        
        # Show summary
        if args.sample_data:
            initializer.cursor.execute("SELECT COUNT(*) as count FROM users")
            user_count = initializer.cursor.fetchone()['count']
            
            initializer.cursor.execute("SELECT COUNT(*) as count FROM bus_routes")
            route_count = initializer.cursor.fetchone()['count']
            
            initializer.cursor.execute("SELECT COUNT(*) as count FROM bookings")
            booking_count = initializer.cursor.fetchone()['count']
            
            print(f"\n📊 Database Summary:")
            print(f"   • Users: {user_count}")
            print(f"   • Bus Routes: {route_count}")
            print(f"   • Sample Bookings: {booking_count}")
            print(f"   • Schema Version: 1.0.0")
        
    except KeyboardInterrupt:
        print("\n⚠️ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        sys.exit(1)
    finally:
        initializer.disconnect()


if __name__ == "__main__":
    main()