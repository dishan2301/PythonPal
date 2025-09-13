"""
Smart Bus Optimization System - Enhanced Database Utilities

This module provides comprehensive database utilities for ticket booking,
payment processing, seat selection, and user management operations.

Key Features:
- Secure user authentication with salted password hashing
- Seat-level booking operations with atomic reservations
- Route and schedule queries with real-time seat availability
- Comprehensive booking management with integrity checks
- Payment processing with amount validation
- Analytics and reporting
"""

import os
import json
import logging
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta, date
from decimal import Decimal
from typing import List, Dict, Optional, Tuple, Union
import uuid
import hashlib
import secrets
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Enhanced database manager for Smart Bus System operations with seat selection"""
    
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable not set")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = None
        try:
            conn = psycopg2.connect(self.database_url)
            conn.autocommit = False  # Use transactions for atomic operations
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    @contextmanager
    def get_cursor(self, conn=None):
        """Context manager for database cursors"""
        if conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            try:
                yield cursor
            finally:
                cursor.close()
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor(cursor_factory=RealDictCursor)
                try:
                    yield cursor
                finally:
                    cursor.close()

    # =============================================
    # ENHANCED PASSWORD SECURITY
    # =============================================
    
    def _generate_salt(self) -> str:
        """Generate a random salt for password hashing"""
        return secrets.token_hex(16)
    
    def _hash_password(self, password: str, salt: str) -> str:
        """Hash password with salt using PBKDF2 (more secure than simple SHA-256)"""
        # Using PBKDF2 with 100,000 iterations for better security
        import hashlib
        
        # Convert to bytes
        password_bytes = password.encode('utf-8')
        salt_bytes = salt.encode('utf-8')
        
        # Use PBKDF2 with SHA-256
        key = hashlib.pbkdf2_hmac('sha256', password_bytes, salt_bytes, 100000)
        return key.hex()
    
    def _verify_password(self, password: str, salt: str, hashed_password: str) -> bool:
        """Verify password against stored hash"""
        return self._hash_password(password, salt) == hashed_password

    # =============================================
    # USER MANAGEMENT OPERATIONS (Enhanced)
    # =============================================
    
    def create_user(self, name: str, email: str, phone: str, password: str, 
                   date_of_birth: Optional[date] = None, gender: Optional[str] = None,
                   address: Optional[str] = None) -> Dict:
        """Create a new user account with secure password hashing"""
        try:
            # Generate salt and hash password securely
            salt = self._generate_salt()
            password_hash = self._hash_password(password, salt)
            
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    cursor.execute("""
                        INSERT INTO users (name, email, phone, password_hash, salt, date_of_birth, 
                                         gender, address, city, state)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Ahmedabad', 'Gujarat')
                        RETURNING user_id, name, email, phone, created_at
                    """, (name, email, phone, password_hash, salt, date_of_birth, gender, address))
                    
                    user = cursor.fetchone()
                    conn.commit()
                    logger.info(f"Created user: {email}")
                    return dict(user)
                    
        except psycopg2.IntegrityError as e:
            if 'email' in str(e):
                raise ValueError("Email address already exists")
            elif 'phone' in str(e):
                raise ValueError("Phone number already exists")
            else:
                raise ValueError(f"User creation failed: {e}")
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise
    
    def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        """Authenticate user login with secure password verification"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    cursor.execute("""
                        SELECT user_id, name, email, phone, status, created_at, password_hash, salt
                        FROM users 
                        WHERE email = %s AND status = 'active'
                    """, (email,))
                    
                    user = cursor.fetchone()
                    if user and self._verify_password(password, user['salt'], user['password_hash']):
                        # Update last login
                        cursor.execute("""
                            UPDATE users SET last_login_at = CURRENT_TIMESTAMP 
                            WHERE user_id = %s
                        """, (user['user_id'],))
                        conn.commit()
                        
                        # Remove sensitive data from response
                        user_data = dict(user)
                        del user_data['password_hash']
                        del user_data['salt']
                        
                        logger.info(f"User authenticated: {email}")
                        return user_data
                    
                    return None
                    
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            raise

    # =============================================
    # SEAT MANAGEMENT OPERATIONS (New)
    # =============================================
    
    def get_available_seats(self, schedule_id: int, departure_date: date) -> List[Dict]:
        """Get all available seats for a specific schedule and date"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        ss.schedule_seat_id,
                        ss.seat_number,
                        ss.seat_class,
                        ss.seat_price,
                        bsm.seat_position,
                        bsm.row_number,
                        bsm.is_accessible
                    FROM schedule_seats ss
                    JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
                    JOIN bus_seat_map bsm ON bs.bus_type = bsm.bus_type AND ss.seat_number = bsm.seat_number
                    WHERE ss.schedule_id = %s 
                        AND ss.departure_date = %s 
                        AND ss.status = 'available'
                    ORDER BY bsm.row_number, ss.seat_number
                """, (schedule_id, departure_date))
                
                seats = cursor.fetchall()
                return [dict(seat) for seat in seats]
                
        except Exception as e:
            logger.error(f"Error getting available seats: {e}")
            raise
    
    def initialize_schedule_seats(self, schedule_id: int, departure_date: date, 
                                base_price: Decimal = Decimal('500.00')) -> int:
        """Initialize seats for a new schedule/date combination"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    cursor.execute("""
                        SELECT initialize_schedule_seats(%s, %s, %s)
                    """, (schedule_id, departure_date, base_price))
                    
                    result = cursor.fetchone()
                    seat_count = result[0] if result else 0
                    conn.commit()
                    
                    logger.info(f"Initialized {seat_count} seats for schedule {schedule_id} on {departure_date}")
                    return seat_count
                    
        except Exception as e:
            logger.error(f"Error initializing schedule seats: {e}")
            raise
    
    def reserve_seats_atomic(self, booking_id: str, seat_numbers: List[str], 
                           passenger_details: List[Dict]) -> bool:
        """Atomically reserve specific seats for a booking"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    # Convert passenger details to JSONB array format
                    passenger_jsonb = [json.dumps(p) for p in passenger_details]
                    
                    cursor.execute("""
                        SELECT reserve_seats_atomic(%s, %s, %s)
                    """, (booking_id, seat_numbers, passenger_jsonb))
                    
                    result = cursor.fetchone()
                    success = result[0] if result else False
                    
                    if success:
                        conn.commit()
                        logger.info(f"Successfully reserved seats {seat_numbers} for booking {booking_id}")
                    else:
                        conn.rollback()
                        logger.warning(f"Failed to reserve seats {seat_numbers} for booking {booking_id}")
                    
                    return success
                    
        except Exception as e:
            logger.error(f"Error reserving seats atomically: {e}")
            raise
    
    def get_seat_assignments(self, booking_id: str) -> List[Dict]:
        """Get seat assignments for a specific booking"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        sa.assignment_id,
                        ss.seat_number,
                        ss.seat_class,
                        bsm.seat_position,
                        bsm.row_number,
                        sa.passenger_name,
                        sa.passenger_age,
                        sa.passenger_gender
                    FROM seat_assignments sa
                    JOIN schedule_seats ss ON sa.schedule_seat_id = ss.schedule_seat_id
                    JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
                    JOIN bus_seat_map bsm ON bs.bus_type = bsm.bus_type AND ss.seat_number = bsm.seat_number
                    WHERE sa.booking_id = %s
                    ORDER BY ss.seat_number
                """, (booking_id,))
                
                assignments = cursor.fetchall()
                return [dict(assignment) for assignment in assignments]
                
        except Exception as e:
            logger.error(f"Error getting seat assignments: {e}")
            raise

    # =============================================
    # ENHANCED BOOKING OPERATIONS
    # =============================================
    
    def create_booking_with_seats(self, user_id: int, ticket_id: str, seat_numbers: List[str],
                                passenger_details: List[Dict], special_requests: Optional[str] = None) -> Dict:
        """Create a booking with specific seat assignments"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    # Start transaction
                    cursor.execute("BEGIN")
                    
                    # Get ticket information
                    cursor.execute("""
                        SELECT final_price, schedule_id
                        FROM tickets 
                        WHERE ticket_id = %s AND status = 'available'
                    """, (ticket_id,))
                    
                    ticket = cursor.fetchone()
                    if not ticket:
                        raise ValueError("Ticket not found or not available")
                    
                    unit_price = ticket['final_price']
                    quantity = len(seat_numbers)
                    
                    # Calculate amounts
                    subtotal = unit_price * quantity
                    tax_amount = subtotal * Decimal('0.05')  # 5% tax
                    service_fee = Decimal('25.00')  # Fixed service fee
                    discount_amount = Decimal('0.00')
                    
                    # Create booking (triggers will auto-generate reference and total)
                    cursor.execute("""
                        INSERT INTO bookings (
                            user_id, ticket_id, quantity, unit_price, 
                            tax_amount, service_fee, discount_amount,
                            passenger_details, special_requests, status
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending')
                        RETURNING booking_id, booking_reference, total_amount
                    """, (user_id, ticket_id, quantity, unit_price, tax_amount, 
                         service_fee, discount_amount, json.dumps(passenger_details), special_requests))
                    
                    booking = cursor.fetchone()
                    booking_id = booking['booking_id']
                    
                    # Reserve seats atomically
                    success = self.reserve_seats_atomic(str(booking_id), seat_numbers, passenger_details)
                    
                    if not success:
                        conn.rollback()
                        raise ValueError("Unable to reserve selected seats")
                    
                    conn.commit()
                    
                    logger.info(f"Created booking {booking['booking_reference']} with seats {seat_numbers}")
                    return dict(booking)
                    
        except Exception as e:
            logger.error(f"Error creating booking with seats: {e}")
            raise
    
    def confirm_booking_payment(self, booking_id: str, payment_details: Dict) -> Dict:
        """Confirm booking after successful payment"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    # Start transaction
                    cursor.execute("BEGIN")
                    
                    # Get booking details
                    cursor.execute("""
                        SELECT booking_id, total_amount, status
                        FROM bookings 
                        WHERE booking_id = %s
                    """, (booking_id,))
                    
                    booking = cursor.fetchone()
                    if not booking:
                        raise ValueError("Booking not found")
                    
                    if booking['status'] != 'pending':
                        raise ValueError(f"Booking is not in pending status: {booking['status']}")
                    
                    # Create payment record (triggers will auto-generate reference)
                    cursor.execute("""
                        INSERT INTO payments (
                            booking_id, amount, payment_method, payment_gateway,
                            gateway_transaction_id, status
                        )
                        VALUES (%s, %s, %s, %s, %s, 'completed')
                        RETURNING payment_id, payment_reference
                    """, (booking_id, booking['total_amount'], 
                         payment_details.get('method'), payment_details.get('gateway'),
                         payment_details.get('transaction_id')))
                    
                    payment = cursor.fetchone()
                    
                    # Update booking status to confirmed
                    cursor.execute("""
                        UPDATE bookings 
                        SET status = 'confirmed'
                        WHERE booking_id = %s
                    """, (booking_id,))
                    
                    conn.commit()
                    
                    logger.info(f"Confirmed booking {booking_id} with payment {payment['payment_reference']}")
                    return dict(payment)
                    
        except Exception as e:
            logger.error(f"Error confirming booking payment: {e}")
            raise
    
    def cancel_booking(self, booking_id: str, cancellation_reason: str = None) -> bool:
        """Cancel a booking and release associated seats"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    cursor.execute("""
                        UPDATE bookings 
                        SET status = 'cancelled', 
                            cancellation_reason = %s
                        WHERE booking_id = %s AND status IN ('pending', 'confirmed')
                        RETURNING booking_id
                    """, (cancellation_reason, booking_id))
                    
                    result = cursor.fetchone()
                    if result:
                        conn.commit()
                        logger.info(f"Cancelled booking {booking_id}")
                        return True
                    else:
                        logger.warning(f"Could not cancel booking {booking_id} - not found or not cancellable")
                        return False
                        
        except Exception as e:
            logger.error(f"Error cancelling booking: {e}")
            raise

    # =============================================
    # ROUTE AND SCHEDULE QUERIES (Enhanced)
    # =============================================
    
    def search_routes(self, origin: Optional[str] = None, destination: Optional[str] = None) -> List[Dict]:
        """Search available bus routes"""
        try:
            with self.get_cursor() as cursor:
                query = """
                    SELECT br.route_id, br.route_name, br.route_code, br.description,
                           br.total_distance_km, br.estimated_duration_minutes,
                           br.route_type, br.base_fare,
                           origin.stop_name as origin_stop,
                           dest.stop_name as destination_stop,
                           COUNT(bs.schedule_id) as daily_schedules
                    FROM bus_routes br
                    JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    LEFT JOIN bus_schedules bs ON br.route_id = bs.route_id AND bs.status = 'active'
                    WHERE br.status = 'active'
                """
                
                params = []
                if origin:
                    query += " AND origin.stop_name ILIKE %s"
                    params.append(f"%{origin}%")
                
                if destination:
                    query += " AND dest.stop_name ILIKE %s"
                    params.append(f"%{destination}%")
                
                query += " GROUP BY br.route_id, origin.stop_name, dest.stop_name ORDER BY br.route_name"
                
                cursor.execute(query, params)
                routes = cursor.fetchall()
                return [dict(route) for route in routes]
                
        except Exception as e:
            logger.error(f"Error searching routes: {e}")
            raise
    
    def get_route_schedules_with_seats(self, route_id: int, travel_date: Optional[date] = None) -> List[Dict]:
        """Get schedules for a specific route with seat availability"""
        try:
            if not travel_date:
                travel_date = datetime.now().date()
            
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        bs.schedule_id, 
                        bs.departure_time, 
                        bs.arrival_time,
                        bs.bus_number, 
                        bs.bus_type,
                        bs.driver_name,
                        bs.schedule_type, 
                        br.route_name, 
                        br.estimated_duration_minutes,
                        COUNT(ss.schedule_seat_id) as total_seats,
                        COUNT(CASE WHEN ss.status = 'available' THEN 1 END) as available_seats,
                        COUNT(CASE WHEN ss.status = 'booked' THEN 1 END) as booked_seats,
                        MIN(ss.seat_price) as min_price,
                        MAX(ss.seat_price) as max_price
                    FROM bus_schedules bs
                    JOIN bus_routes br ON bs.route_id = br.route_id
                    LEFT JOIN schedule_seats ss ON bs.schedule_id = ss.schedule_id 
                        AND ss.departure_date = %s
                    WHERE bs.route_id = %s AND bs.status = 'active'
                        AND (bs.effective_to IS NULL OR bs.effective_to >= %s)
                        AND bs.effective_from <= %s
                    GROUP BY bs.schedule_id, br.route_name, br.estimated_duration_minutes
                    ORDER BY bs.departure_time
                """, (travel_date, route_id, travel_date, travel_date))
                
                schedules = cursor.fetchall()
                return [dict(schedule) for schedule in schedules]
                
        except Exception as e:
            logger.error(f"Error getting route schedules: {e}")
            raise

    # =============================================
    # ANALYTICS AND REPORTING
    # =============================================
    
    def get_booking_analytics(self, from_date: Optional[date] = None, 
                            to_date: Optional[date] = None) -> Dict:
        """Get comprehensive booking analytics"""
        try:
            if not from_date:
                from_date = datetime.now().date() - timedelta(days=30)
            if not to_date:
                to_date = datetime.now().date()
            
            with self.get_cursor() as cursor:
                # Get overall stats
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_bookings,
                        COUNT(CASE WHEN status = 'confirmed' THEN 1 END) as confirmed_bookings,
                        COUNT(CASE WHEN status = 'cancelled' THEN 1 END) as cancelled_bookings,
                        COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_bookings,
                        COALESCE(SUM(CASE WHEN status = 'confirmed' THEN total_amount END), 0) as total_revenue,
                        COALESCE(AVG(CASE WHEN status = 'confirmed' THEN total_amount END), 0) as avg_booking_value
                    FROM bookings 
                    WHERE booking_date::date BETWEEN %s AND %s
                """, (from_date, to_date))
                
                overall_stats = cursor.fetchone()
                
                # Get seat utilization
                cursor.execute("""
                    SELECT 
                        COUNT(DISTINCT ss.schedule_seat_id) as total_seats_offered,
                        COUNT(DISTINCT sa.schedule_seat_id) as seats_booked,
                        CASE 
                            WHEN COUNT(DISTINCT ss.schedule_seat_id) > 0 THEN
                                ROUND((COUNT(DISTINCT sa.schedule_seat_id)::DECIMAL / 
                                       COUNT(DISTINCT ss.schedule_seat_id)) * 100, 2)
                            ELSE 0
                        END as utilization_rate
                    FROM schedule_seats ss
                    LEFT JOIN seat_assignments sa ON ss.schedule_seat_id = sa.schedule_seat_id
                    LEFT JOIN bookings b ON sa.booking_id = b.booking_id 
                        AND b.status = 'confirmed'
                    WHERE ss.departure_date BETWEEN %s AND %s
                """, (from_date, to_date))
                
                seat_stats = cursor.fetchone()
                
                analytics = {
                    'period': {'from': from_date, 'to': to_date},
                    'bookings': dict(overall_stats),
                    'seats': dict(seat_stats)
                }
                
                return analytics
                
        except Exception as e:
            logger.error(f"Error getting booking analytics: {e}")
            raise
    
    def cleanup_expired_locks(self) -> int:
        """Clean up expired seat locks from pending bookings"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    cursor.execute("""
                        UPDATE bookings 
                        SET status = 'cancelled', 
                            cancellation_reason = 'Payment timeout - seat lock expired'
                        WHERE status = 'pending' 
                            AND seat_lock_expires_at IS NOT NULL 
                            AND seat_lock_expires_at < CURRENT_TIMESTAMP
                        RETURNING booking_id
                    """)
                    
                    expired_bookings = cursor.fetchall()
                    count = len(expired_bookings)
                    
                    if count > 0:
                        conn.commit()
                        logger.info(f"Cleaned up {count} expired booking locks")
                    
                    return count
                    
        except Exception as e:
            logger.error(f"Error cleaning up expired locks: {e}")
            raise

    # =============================================
    # UTILITY METHODS
    # =============================================
    
    def get_all_bus_stops(self) -> List[Dict]:
        """Get all active bus stops"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT stop_id, stop_name, stop_code, latitude, longitude, 
                           address, city, facilities
                    FROM bus_stops 
                    WHERE status = 'active'
                    ORDER BY stop_name
                """)
                
                stops = cursor.fetchall()
                return [dict(stop) for stop in stops]
                
        except Exception as e:
            logger.error(f"Error getting bus stops: {e}")
            raise
    
    # =============================================
    # BOOKING MANAGEMENT OPERATIONS (Enhanced)
    # =============================================
    
    def get_user_bookings(self, user_id: int, status: Optional[str] = None, 
                         limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get all bookings for a user with detailed information"""
        try:
            with self.get_cursor() as cursor:
                query = """
                    SELECT 
                        b.booking_id, b.booking_reference, b.quantity, b.total_amount,
                        b.status, b.booking_date, b.passenger_details, b.special_requests,
                        b.cancellation_reason, b.cancellation_date,
                        br.route_name, br.route_code, br.total_distance_km,
                        origin.stop_name as origin_stop, dest.stop_name as destination_stop,
                        bs.departure_time, bs.arrival_time, bs.bus_number, bs.bus_type,
                        ss.departure_date, ss.seat_number, ss.seat_class, ss.seat_price,
                        p.payment_id, p.payment_reference, p.payment_method, 
                        p.status as payment_status, p.amount as payment_amount,
                        p.payment_date, p.payment_gateway,
                        sa.passenger_name, sa.passenger_age, sa.passenger_gender,
                        COUNT(*) OVER() as total_count
                    FROM bookings b
                    LEFT JOIN seat_assignments sa ON b.booking_id = sa.booking_id
                    LEFT JOIN schedule_seats ss ON sa.schedule_seat_id = ss.schedule_seat_id
                    LEFT JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
                    LEFT JOIN bus_routes br ON bs.route_id = br.route_id
                    LEFT JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    LEFT JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    LEFT JOIN payments p ON b.booking_id = p.booking_id
                    WHERE b.user_id = %s
                """
                
                params = [user_id]
                if status:
                    query += " AND b.status = %s"
                    params.append(status)
                
                query += " ORDER BY b.booking_date DESC LIMIT %s OFFSET %s"
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                bookings = cursor.fetchall()
                return [dict(booking) for booking in bookings]
                
        except Exception as e:
            logger.error(f"Error getting user bookings: {e}")
            raise
    
    def get_booking_details(self, booking_id: str, user_id: Optional[int] = None) -> Optional[Dict]:
        """Get comprehensive booking details with all related information"""
        try:
            with self.get_cursor() as cursor:
                query = """
                    SELECT 
                        b.*, br.route_name, br.route_code, br.total_distance_km,
                        br.estimated_duration_minutes,
                        origin.stop_name as origin_stop, origin.address as origin_address,
                        dest.stop_name as destination_stop, dest.address as destination_address,
                        bs.departure_time, bs.arrival_time, bs.bus_number, bs.bus_type,
                        bs.driver_name, ss.departure_date,
                        p.payment_id, p.payment_reference, p.payment_method, 
                        p.status as payment_status, p.amount as payment_amount,
                        p.payment_date, p.payment_gateway, p.gateway_transaction_id,
                        -- Aggregated seat information
                        array_agg(DISTINCT ss.seat_number ORDER BY ss.seat_number) as seat_numbers,
                        array_agg(DISTINCT ss.seat_class ORDER BY ss.seat_number) as seat_classes,
                        -- Passenger information
                        array_agg(DISTINCT sa.passenger_name ORDER BY ss.seat_number) as passenger_names,
                        array_agg(DISTINCT sa.passenger_age ORDER BY ss.seat_number) as passenger_ages,
                        array_agg(DISTINCT sa.passenger_gender ORDER BY ss.seat_number) as passenger_genders
                    FROM bookings b
                    LEFT JOIN seat_assignments sa ON b.booking_id = sa.booking_id
                    LEFT JOIN schedule_seats ss ON sa.schedule_seat_id = ss.schedule_seat_id
                    LEFT JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
                    LEFT JOIN bus_routes br ON bs.route_id = br.route_id
                    LEFT JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    LEFT JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    LEFT JOIN payments p ON b.booking_id = p.booking_id
                    WHERE b.booking_id = %s
                """
                
                params = [booking_id]
                if user_id:
                    query += " AND b.user_id = %s"
                    params.append(user_id)
                
                query += " GROUP BY b.booking_id, br.route_id, origin.stop_id, dest.stop_id, bs.schedule_id, ss.departure_date, p.payment_id"
                
                cursor.execute(query, params)
                booking = cursor.fetchone()
                return dict(booking) if booking else None
                
        except Exception as e:
            logger.error(f"Error getting booking details: {e}")
            raise
    
    def search_user_bookings(self, user_id: int, search_term: str) -> List[Dict]:
        """Search user bookings by reference, route, or date"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT DISTINCT
                        b.booking_id, b.booking_reference, b.status, b.total_amount, b.booking_date,
                        br.route_name, br.route_code,
                        origin.stop_name as origin_stop, dest.stop_name as destination_stop,
                        ss.departure_date, bs.departure_time, bs.bus_number
                    FROM bookings b
                    LEFT JOIN seat_assignments sa ON b.booking_id = sa.booking_id
                    LEFT JOIN schedule_seats ss ON sa.schedule_seat_id = ss.schedule_seat_id
                    LEFT JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
                    LEFT JOIN bus_routes br ON bs.route_id = br.route_id
                    LEFT JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    LEFT JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    WHERE b.user_id = %s
                        AND (
                            b.booking_reference ILIKE %s
                            OR br.route_name ILIKE %s
                            OR br.route_code ILIKE %s
                            OR origin.stop_name ILIKE %s
                            OR dest.stop_name ILIKE %s
                            OR bs.bus_number ILIKE %s
                            OR ss.departure_date::text ILIKE %s
                        )
                    ORDER BY b.booking_date DESC
                """, (user_id, f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", 
                     f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
                
                bookings = cursor.fetchall()
                return [dict(booking) for booking in bookings]
                
        except Exception as e:
            logger.error(f"Error searching user bookings: {e}")
            raise
    
    def can_cancel_booking(self, booking_id: str, user_id: int) -> Tuple[bool, str]:
        """Check if a booking can be cancelled and return reason if not"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT b.status, ss.departure_date, bs.departure_time,
                           EXTRACT(EPOCH FROM (
                               ss.departure_date + bs.departure_time - CURRENT_TIMESTAMP
                           )) / 3600 as hours_until_departure
                    FROM bookings b
                    LEFT JOIN seat_assignments sa ON b.booking_id = sa.booking_id
                    LEFT JOIN schedule_seats ss ON sa.schedule_seat_id = ss.schedule_seat_id
                    LEFT JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
                    WHERE b.booking_id = %s AND b.user_id = %s
                    LIMIT 1
                """, (booking_id, user_id))
                
                result = cursor.fetchone()
                if not result:
                    return False, "Booking not found"
                
                if result['status'] not in ['pending', 'confirmed']:
                    return False, f"Cannot cancel booking with status: {result['status']}"
                
                hours_until = result['hours_until_departure'] or 0
                if hours_until < 0:
                    return False, "Cannot cancel booking for past journeys"
                
                return True, f"Can cancel - {hours_until:.1f} hours until departure"
                
        except Exception as e:
            logger.error(f"Error checking cancellation eligibility: {e}")
            return False, f"Error checking cancellation: {str(e)}"
    
    def calculate_refund_amount(self, booking_id: str) -> Tuple[Decimal, str]:
        """Calculate refund amount based on cancellation timing"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT b.total_amount, ss.departure_date, bs.departure_time,
                           EXTRACT(EPOCH FROM (
                               ss.departure_date + bs.departure_time - CURRENT_TIMESTAMP
                           )) / 3600 as hours_until_departure
                    FROM bookings b
                    LEFT JOIN seat_assignments sa ON b.booking_id = sa.booking_id
                    LEFT JOIN schedule_seats ss ON sa.schedule_seat_id = ss.schedule_seat_id
                    LEFT JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
                    WHERE b.booking_id = %s
                    LIMIT 1
                """, (booking_id,))
                
                result = cursor.fetchone()
                if not result:
                    return Decimal('0'), "Booking not found"
                
                total_amount = result['total_amount']
                hours_until = result['hours_until_departure'] or 0
                
                if hours_until >= 24:
                    # Full refund for cancellation 24+ hours before departure
                    refund_amount = total_amount
                    policy = "Full refund - cancelled 24+ hours before departure"
                elif hours_until >= 4:
                    # 50% refund for cancellation 4-24 hours before departure
                    refund_amount = total_amount * Decimal('0.5')
                    policy = "50% refund - cancelled 4-24 hours before departure"
                else:
                    # No refund for cancellation less than 4 hours before departure
                    refund_amount = Decimal('0')
                    policy = "No refund - cancelled less than 4 hours before departure"
                
                return refund_amount, policy
                
        except Exception as e:
            logger.error(f"Error calculating refund: {e}")
            return Decimal('0'), f"Error calculating refund: {str(e)}"
    
    def process_refund(self, booking_id: str, refund_amount: Decimal, 
                      refund_reason: str) -> Dict:
        """Process refund for cancelled booking"""
        try:
            with self.get_connection() as conn:
                with self.get_cursor(conn) as cursor:
                    # Create refund record
                    cursor.execute("""
                        INSERT INTO payments (
                            booking_id, amount, payment_method, status, payment_gateway,
                            gateway_transaction_id, refund_reason
                        )
                        VALUES (%s, %s, 'refund', 'completed', 'internal', %s, %s)
                        RETURNING payment_id, payment_reference, payment_date
                    """, (booking_id, -refund_amount, f"REFUND-{uuid.uuid4().hex[:8].upper()}", refund_reason))
                    
                    refund = cursor.fetchone()
                    conn.commit()
                    
                    logger.info(f"Processed refund of ₹{refund_amount} for booking {booking_id}")
                    return dict(refund)
                    
        except Exception as e:
            logger.error(f"Error processing refund: {e}")
            raise

    def health_check(self) -> Dict:
        """Perform database health check"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.execute("SELECT COUNT(*) FROM users")
                user_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = 'pending'")
                pending_bookings = cursor.fetchone()[0]
                
                return {
                    'status': 'healthy',
                    'user_count': user_count,
                    'pending_bookings': pending_bookings,
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return {
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }

# =============================================
# LEGACY COMPATIBILITY WRAPPER
# =============================================

# For backward compatibility, maintain the old class name
DatabaseManagerLegacy = DatabaseManager