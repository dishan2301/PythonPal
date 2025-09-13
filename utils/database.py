"""
Smart Bus Optimization System - Database Utilities

This module provides comprehensive database utilities for ticket booking,
payment processing, and user management operations.

Key Features:
- User authentication and management
- Route and schedule queries
- Ticket booking operations
- Payment processing
- Booking management
- Analytics and reporting
"""

import os
import json
import logging
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta, date
from decimal import Decimal
from typing import List, Dict, Optional, Tuple
import uuid
import hashlib
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Main database manager for Smart Bus System operations"""
    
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
            conn.autocommit = True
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
    def get_cursor(self):
        """Context manager for database cursors"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            try:
                yield cursor
            finally:
                cursor.close()

    # =============================================
    # USER MANAGEMENT OPERATIONS
    # =============================================
    
    def create_user(self, name: str, email: str, phone: str, password: str, 
                   date_of_birth: Optional[date] = None, gender: Optional[str] = None,
                   address: Optional[str] = None) -> Dict:
        """Create a new user account"""
        try:
            # Hash password (in production, use proper hashing like bcrypt)
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            with self.get_cursor() as cursor:
                cursor.execute("""
                    INSERT INTO users (name, email, phone, password_hash, date_of_birth, 
                                     gender, address, city, state)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'Ahmedabad', 'Gujarat')
                    RETURNING user_id, name, email, phone, created_at
                """, (name, email, phone, password_hash, date_of_birth, gender, address))
                
                user = cursor.fetchone()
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
        """Authenticate user login"""
        try:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT user_id, name, email, phone, status, created_at
                    FROM users 
                    WHERE email = %s AND password_hash = %s AND status = 'active'
                """, (email, password_hash))
                
                user = cursor.fetchone()
                if user:
                    # Update last login
                    cursor.execute("""
                        UPDATE users SET last_login_at = CURRENT_TIMESTAMP 
                        WHERE user_id = %s
                    """, (user['user_id'],))
                    
                    logger.info(f"User authenticated: {email}")
                    return dict(user)
                
                return None
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            raise
    
    def get_user_profile(self, user_id: int) -> Optional[Dict]:
        """Get complete user profile information"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT user_id, name, email, phone, date_of_birth, gender,
                           address, city, state, status, email_verified, phone_verified,
                           created_at, last_login_at
                    FROM users WHERE user_id = %s
                """, (user_id,))
                
                user = cursor.fetchone()
                return dict(user) if user else None
                
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            raise

    # =============================================
    # ROUTE AND SCHEDULE QUERIES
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
    
    def get_route_schedules(self, route_id: int, travel_date: Optional[date] = None) -> List[Dict]:
        """Get schedules for a specific route"""
        try:
            if not travel_date:
                travel_date = datetime.now().date()
            
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT bs.schedule_id, bs.departure_time, bs.arrival_time,
                           bs.bus_capacity, bs.bus_number, bs.driver_name,
                           bs.schedule_type, br.route_name, br.estimated_duration_minutes,
                           COUNT(t.ticket_id) as available_ticket_types,
                           SUM(t.available_seats) as total_available_seats
                    FROM bus_schedules bs
                    JOIN bus_routes br ON bs.route_id = br.route_id
                    LEFT JOIN tickets t ON bs.schedule_id = t.schedule_id 
                        AND t.departure_date = %s AND t.status = 'available'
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
    # TICKET OPERATIONS
    # =============================================
    
    def search_available_tickets(self, route_id: Optional[int] = None, 
                               departure_date: Optional[date] = None,
                               ticket_type: str = 'adult') -> List[Dict]:
        """Search for available tickets"""
        try:
            if not departure_date:
                departure_date = datetime.now().date()
            
            with self.get_cursor() as cursor:
                query = """
                    SELECT t.ticket_id, t.departure_date, t.ticket_type, 
                           t.final_price, t.available_seats, t.cancellation_allowed,
                           br.route_name, br.route_code, bs.departure_time, 
                           bs.arrival_time, bs.bus_capacity,
                           origin.stop_name as origin_stop,
                           dest.stop_name as destination_stop,
                           br.total_distance_km, br.estimated_duration_minutes
                    FROM tickets t
                    JOIN bus_schedules bs ON t.schedule_id = bs.schedule_id
                    JOIN bus_routes br ON bs.route_id = br.route_id
                    JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    WHERE t.status = 'available' 
                        AND t.departure_date >= %s
                        AND t.available_seats > 0
                        AND bs.status = 'active'
                        AND br.status = 'active'
                        AND t.ticket_type = %s
                """
                
                params = [departure_date, ticket_type]
                
                if route_id:
                    query += " AND br.route_id = %s"
                    params.append(route_id)
                
                query += " ORDER BY t.departure_date, bs.departure_time"
                
                cursor.execute(query, params)
                tickets = cursor.fetchall()
                return [dict(ticket) for ticket in tickets]
                
        except Exception as e:
            logger.error(f"Error searching tickets: {e}")
            raise
    
    def get_ticket_details(self, ticket_id: str) -> Optional[Dict]:
        """Get detailed ticket information"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT t.*, bs.departure_time, bs.arrival_time, bs.bus_number,
                           br.route_name, br.route_code, br.total_distance_km,
                           origin.stop_name as origin_stop, origin.stop_code as origin_code,
                           dest.stop_name as destination_stop, dest.stop_code as dest_code
                    FROM tickets t
                    JOIN bus_schedules bs ON t.schedule_id = bs.schedule_id
                    JOIN bus_routes br ON bs.route_id = br.route_id
                    JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    WHERE t.ticket_id = %s
                """, (ticket_id,))
                
                ticket = cursor.fetchone()
                return dict(ticket) if ticket else None
                
        except Exception as e:
            logger.error(f"Error getting ticket details: {e}")
            raise

    # =============================================
    # BOOKING OPERATIONS
    # =============================================
    
    def create_booking(self, user_id: int, ticket_id: str, quantity: int, 
                      passenger_details: List[Dict], special_requests: Optional[str] = None) -> Dict:
        """Create a new ticket booking"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    conn.autocommit = False
                    
                    # Get ticket details and check availability
                    cursor.execute("""
                        SELECT final_price, available_seats, ticket_type
                        FROM tickets WHERE ticket_id = %s AND status = 'available'
                    """, (ticket_id,))
                    
                    ticket = cursor.fetchone()
                    if not ticket:
                        raise ValueError("Ticket not available")
                    
                    if ticket['available_seats'] < quantity:
                        raise ValueError(f"Only {ticket['available_seats']} seats available")
                    
                    # Calculate pricing
                    unit_price = ticket['final_price']
                    tax_rate = Decimal('0.05')  # 5% tax
                    service_fee = Decimal('10.00')  # Fixed service fee
                    
                    subtotal = Decimal(str(unit_price)) * quantity
                    tax_amount = subtotal * tax_rate
                    
                    # Create booking
                    cursor.execute("""
                        INSERT INTO bookings (user_id, ticket_id, quantity, unit_price,
                                            tax_amount, service_fee, passenger_details,
                                            special_requests, status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'pending')
                        RETURNING booking_id, booking_reference, total_amount, created_at
                    """, (user_id, ticket_id, quantity, unit_price, 
                         float(tax_amount), float(service_fee), 
                         json.dumps(passenger_details), special_requests))
                    
                    booking = cursor.fetchone()
                    conn.commit()
                    
                    logger.info(f"Created booking: {booking['booking_reference']}")
                    return dict(booking)
                    
        except Exception as e:
            logger.error(f"Error creating booking: {e}")
            raise
    
    def get_user_bookings(self, user_id: int, status: Optional[str] = None) -> List[Dict]:
        """Get all bookings for a user"""
        try:
            with self.get_cursor() as cursor:
                query = """
                    SELECT b.booking_id, b.booking_reference, b.quantity, b.total_amount,
                           b.status, b.booking_date, b.passenger_details,
                           br.route_name, origin.stop_name as origin_stop,
                           dest.stop_name as destination_stop, bs.departure_time,
                           t.departure_date, t.ticket_type, p.status as payment_status
                    FROM bookings b
                    JOIN tickets t ON b.ticket_id = t.ticket_id
                    JOIN bus_schedules bs ON t.schedule_id = bs.schedule_id
                    JOIN bus_routes br ON bs.route_id = br.route_id
                    JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    LEFT JOIN payments p ON b.booking_id = p.booking_id
                    WHERE b.user_id = %s
                """
                
                params = [user_id]
                if status:
                    query += " AND b.status = %s"
                    params.append(status)
                
                query += " ORDER BY b.booking_date DESC"
                
                cursor.execute(query, params)
                bookings = cursor.fetchall()
                return [dict(booking) for booking in bookings]
                
        except Exception as e:
            logger.error(f"Error getting user bookings: {e}")
            raise
    
    def get_booking_details(self, booking_id: str, user_id: Optional[int] = None) -> Optional[Dict]:
        """Get complete booking details"""
        try:
            with self.get_cursor() as cursor:
                query = """
                    SELECT b.*, br.route_name, br.route_code,
                           origin.stop_name as origin_stop, dest.stop_name as destination_stop,
                           bs.departure_time, bs.arrival_time, bs.bus_number,
                           t.departure_date, t.ticket_type, t.cancellation_allowed,
                           p.payment_id, p.payment_method, p.status as payment_status,
                           p.amount as payment_amount
                    FROM bookings b
                    JOIN tickets t ON b.ticket_id = t.ticket_id
                    JOIN bus_schedules bs ON t.schedule_id = bs.schedule_id
                    JOIN bus_routes br ON bs.route_id = br.route_id
                    JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
                    JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
                    LEFT JOIN payments p ON b.booking_id = p.booking_id
                    WHERE b.booking_id = %s
                """
                
                params = [booking_id]
                if user_id:
                    query += " AND b.user_id = %s"
                    params.append(user_id)
                
                cursor.execute(query, params)
                booking = cursor.fetchone()
                return dict(booking) if booking else None
                
        except Exception as e:
            logger.error(f"Error getting booking details: {e}")
            raise
    
    def cancel_booking(self, booking_id: str, user_id: int, reason: Optional[str] = None) -> bool:
        """Cancel a booking"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    conn.autocommit = False
                    
                    # Check if booking can be cancelled
                    cursor.execute("""
                        SELECT b.status, t.cancellation_allowed, t.departure_date, t.ticket_id
                        FROM bookings b
                        JOIN tickets t ON b.ticket_id = t.ticket_id
                        WHERE b.booking_id = %s AND b.user_id = %s
                    """, (booking_id, user_id))
                    
                    booking = cursor.fetchone()
                    if not booking:
                        raise ValueError("Booking not found")
                    
                    if booking['status'] in ['cancelled', 'completed']:
                        raise ValueError("Booking cannot be cancelled")
                    
                    if not booking['cancellation_allowed']:
                        raise ValueError("Cancellation not allowed for this ticket")
                    
                    # Check if departure date allows cancellation (24 hours before)
                    if booking['departure_date'] <= datetime.now().date() + timedelta(days=1):
                        raise ValueError("Cannot cancel booking less than 24 hours before departure")
                    
                    # Update booking status
                    cursor.execute("""
                        UPDATE bookings 
                        SET status = 'cancelled', 
                            cancellation_date = CURRENT_TIMESTAMP,
                            cancellation_reason = %s
                        WHERE booking_id = %s
                    """, (reason, booking_id))
                    
                    conn.commit()
                    
                    logger.info(f"Cancelled booking: {booking_id}")
                    return True
                    
        except Exception as e:
            logger.error(f"Error cancelling booking: {e}")
            raise

    # =============================================
    # PAYMENT OPERATIONS
    # =============================================
    
    def create_payment(self, booking_id: str, payment_method: str, 
                      gateway: Optional[str] = None) -> Dict:
        """Create a payment record for a booking"""
        try:
            with self.get_cursor() as cursor:
                # Get booking amount
                cursor.execute("""
                    SELECT total_amount FROM bookings 
                    WHERE booking_id = %s AND status = 'pending'
                """, (booking_id,))
                
                booking = cursor.fetchone()
                if not booking:
                    raise ValueError("Booking not found or not in pending status")
                
                # Create payment record
                cursor.execute("""
                    INSERT INTO payments (booking_id, amount, payment_method, 
                                        payment_gateway, status)
                    VALUES (%s, %s, %s, %s, 'pending')
                    RETURNING payment_id, payment_reference, amount, payment_date
                """, (booking_id, booking['total_amount'], payment_method, gateway))
                
                payment = cursor.fetchone()
                
                logger.info(f"Created payment: {payment['payment_reference']}")
                return dict(payment)
                
        except Exception as e:
            logger.error(f"Error creating payment: {e}")
            raise
    
    def update_payment_status(self, payment_id: str, status: str, 
                            gateway_transaction_id: Optional[str] = None,
                            gateway_response: Optional[Dict] = None,
                            failure_reason: Optional[str] = None) -> bool:
        """Update payment status"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    conn.autocommit = False
                    
                    # Update payment
                    cursor.execute("""
                        UPDATE payments 
                        SET status = %s, 
                            processed_date = CURRENT_TIMESTAMP,
                            gateway_transaction_id = %s,
                            gateway_response = %s,
                            failure_reason = %s
                        WHERE payment_id = %s
                        RETURNING booking_id
                    """, (status, gateway_transaction_id, 
                         json.dumps(gateway_response) if gateway_response else None,
                         failure_reason, payment_id))
                    
                    result = cursor.fetchone()
                    if not result:
                        raise ValueError("Payment not found")
                    
                    # Update booking status if payment is completed
                    if status == 'completed':
                        cursor.execute("""
                            UPDATE bookings 
                            SET status = 'confirmed',
                                confirmation_date = CURRENT_TIMESTAMP
                            WHERE booking_id = %s
                        """, (result['booking_id'],))
                    
                    conn.commit()
                    
                    logger.info(f"Updated payment status: {payment_id} -> {status}")
                    return True
                    
        except Exception as e:
            logger.error(f"Error updating payment status: {e}")
            raise

    # =============================================
    # PROMOTIONAL CODES
    # =============================================
    
    def validate_promo_code(self, code: str, booking_amount: Decimal, 
                          user_id: Optional[int] = None, 
                          route_id: Optional[int] = None) -> Optional[Dict]:
        """Validate and get promotional code details"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM promotional_codes 
                    WHERE code = %s 
                        AND status = 'active'
                        AND valid_from <= CURRENT_DATE 
                        AND valid_to >= CURRENT_DATE
                        AND (usage_limit IS NULL OR used_count < usage_limit)
                        AND minimum_amount <= %s
                """, (code, float(booking_amount)))
                
                promo = cursor.fetchone()
                if not promo:
                    return None
                
                # Calculate discount
                if promo['discount_type'] == 'percentage':
                    discount = booking_amount * (Decimal(str(promo['discount_value'])) / 100)
                    if promo['maximum_discount']:
                        discount = min(discount, Decimal(str(promo['maximum_discount'])))
                else:  # fixed_amount
                    discount = Decimal(str(promo['discount_value']))
                
                # Don't allow discount to exceed booking amount
                discount = min(discount, booking_amount)
                
                promo_dict = dict(promo)
                promo_dict['calculated_discount'] = float(discount)
                
                return promo_dict
                
        except Exception as e:
            logger.error(f"Error validating promo code: {e}")
            raise
    
    def apply_promo_code(self, code: str, booking_id: str) -> bool:
        """Apply promotional code to a booking"""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    conn.autocommit = False
                    
                    # Update promo code usage count
                    cursor.execute("""
                        UPDATE promotional_codes 
                        SET used_count = used_count + 1 
                        WHERE code = %s
                    """, (code,))
                    
                    conn.commit()
                    
                    logger.info(f"Applied promo code {code} to booking {booking_id}")
                    return True
                    
        except Exception as e:
            logger.error(f"Error applying promo code: {e}")
            raise

    # =============================================
    # ANALYTICS AND REPORTING
    # =============================================
    
    def get_route_analytics(self, route_id: Optional[int] = None, 
                          start_date: Optional[date] = None,
                          end_date: Optional[date] = None) -> List[Dict]:
        """Get route performance analytics"""
        try:
            if not start_date:
                start_date = datetime.now().date() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now().date()
            
            with self.get_cursor() as cursor:
                query = """
                    SELECT * FROM route_analytics_view
                    WHERE 1=1
                """
                
                params = []
                if route_id:
                    query += " AND route_id = %s"
                    params.append(route_id)
                
                cursor.execute(query, params)
                analytics = cursor.fetchall()
                return [dict(analytic) for analytic in analytics]
                
        except Exception as e:
            logger.error(f"Error getting route analytics: {e}")
            raise
    
    def get_booking_statistics(self, user_id: Optional[int] = None,
                             start_date: Optional[date] = None,
                             end_date: Optional[date] = None) -> Dict:
        """Get booking statistics"""
        try:
            if not start_date:
                start_date = datetime.now().date() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now().date()
            
            with self.get_cursor() as cursor:
                query = """
                    SELECT 
                        COUNT(*) as total_bookings,
                        COUNT(CASE WHEN status = 'confirmed' THEN 1 END) as confirmed_bookings,
                        COUNT(CASE WHEN status = 'cancelled' THEN 1 END) as cancelled_bookings,
                        COALESCE(SUM(total_amount), 0) as total_revenue,
                        COALESCE(AVG(total_amount), 0) as average_booking_value
                    FROM bookings 
                    WHERE booking_date::date BETWEEN %s AND %s
                """
                
                params = [start_date, end_date]
                if user_id:
                    query += " AND user_id = %s"
                    params.append(user_id)
                
                cursor.execute(query, params)
                stats = cursor.fetchone()
                return dict(stats) if stats else {}
                
        except Exception as e:
            logger.error(f"Error getting booking statistics: {e}")
            raise


# Global database manager instance
db_manager = DatabaseManager()

# Convenience functions for direct use
def search_routes(origin=None, destination=None):
    """Search available bus routes"""
    return db_manager.search_routes(origin, destination)

def search_tickets(route_id=None, departure_date=None, ticket_type='adult'):
    """Search available tickets"""
    return db_manager.search_available_tickets(route_id, departure_date, ticket_type)

def create_booking(user_id, ticket_id, quantity, passenger_details, special_requests=None):
    """Create a new booking"""
    return db_manager.create_booking(user_id, ticket_id, quantity, passenger_details, special_requests)

def get_user_bookings(user_id, status=None):
    """Get user's bookings"""
    return db_manager.get_user_bookings(user_id, status)

def create_payment(booking_id, payment_method, gateway=None):
    """Create payment for booking"""
    return db_manager.create_payment(booking_id, payment_method, gateway)

def get_booking_details(booking_id, user_id=None):
    """Get detailed booking information"""
    return db_manager.get_booking_details(booking_id, user_id)