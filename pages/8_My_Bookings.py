import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, date
import time
import uuid
from decimal import Decimal
import json
import base64
from io import BytesIO
import sys
import os

# Add the utils directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from utils.database_enhanced import DatabaseManager

st.set_page_config(
    page_title="My Bookings - Smart Bus Optimization System",
    page_icon="🎟️",
    layout="wide"
)

# Custom CSS for booking management interface
st.markdown("""
<style>
    .booking-header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(90deg, #6f42c1 0%, #e83e8c 100%);
        border-radius: 0.5rem;
        color: white;
        margin-bottom: 2rem;
    }
    .login-form {
        max-width: 400px;
        margin: 0 auto;
        padding: 2rem;
        background: white;
        border-radius: 0.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        border: 1px solid #dee2e6;
    }
    .booking-card {
        background: white;
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    .booking-card:hover {
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        transform: translateY(-2px);
    }
    .booking-card.confirmed {
        border-left: 4px solid #28a745;
    }
    .booking-card.pending {
        border-left: 4px solid #ffc107;
    }
    .booking-card.cancelled {
        border-left: 4px solid #dc3545;
    }
    .booking-header-info {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    .booking-reference {
        font-size: 1.1rem;
        font-weight: bold;
        color: #495057;
    }
    .booking-status {
        padding: 0.25rem 0.75rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        font-weight: bold;
        text-transform: uppercase;
    }
    .status-confirmed {
        background: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    .status-pending {
        background: #fff3cd;
        color: #856404;
        border: 1px solid #ffeaa7;
    }
    .status-cancelled {
        background: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
    }
    .route-info {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin: 1rem 0;
    }
    .route-arrow {
        color: #6c757d;
        font-size: 1.2rem;
    }
    .ticket-details {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .detail-row {
        display: flex;
        justify-content: space-between;
        padding: 0.5rem 0;
        border-bottom: 1px solid #e9ecef;
    }
    .detail-row:last-child {
        border-bottom: none;
    }
    .detail-label {
        font-weight: bold;
        color: #495057;
    }
    .detail-value {
        color: #6c757d;
    }
    .passenger-card {
        background: white;
        border: 1px solid #e9ecef;
        border-radius: 0.3rem;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .search-container {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border: 1px solid #dee2e6;
    }
    .filters-container {
        display: flex;
        gap: 1rem;
        align-items: center;
        flex-wrap: wrap;
        margin: 1rem 0;
    }
    .action-buttons {
        display: flex;
        gap: 0.5rem;
        margin-top: 1rem;
    }
    .cancel-dialog {
        background: white;
        padding: 2rem;
        border-radius: 0.5rem;
        border: 2px solid #dc3545;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .refund-info {
        background: #e8f5e8;
        padding: 1rem;
        border-radius: 0.3rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .ticket-print {
        font-family: 'Courier New', monospace;
        background: white;
        padding: 2rem;
        border: 2px dashed #6c757d;
        margin: 1rem 0;
        font-size: 0.9rem;
        line-height: 1.4;
    }
    .pagination {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 1rem;
        margin: 2rem 0;
    }
    .no-bookings {
        text-align: center;
        padding: 3rem;
        color: #6c757d;
    }
    .stats-container {
        display: flex;
        gap: 1rem;
        margin: 1rem 0;
    }
    .stat-card {
        flex: 1;
        padding: 1rem;
        background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 0.5rem;
        text-align: center;
    }
    .user-info {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #2196f3;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database manager
@st.cache_resource
def get_db_manager():
    return DatabaseManager()

# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if 'user_authenticated' not in st.session_state:
        st.session_state.user_authenticated = False
    
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    
    if 'bookings_filter' not in st.session_state:
        st.session_state.bookings_filter = 'all'
    
    if 'search_term' not in st.session_state:
        st.session_state.search_term = ''
    
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 1
    
    if 'selected_booking' not in st.session_state:
        st.session_state.selected_booking = None
    
    if 'show_cancel_dialog' not in st.session_state:
        st.session_state.show_cancel_dialog = False

def user_login():
    """Handle user authentication"""
    st.markdown('<div class="booking-header">', unsafe_allow_html=True)
    st.markdown("### 🔐 User Login")
    st.markdown("Please login to view your bookings")
    st.markdown('</div>', unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="login-form">', unsafe_allow_html=True)
        
        with st.form("login_form"):
            st.markdown("#### Enter your credentials")
            email = st.text_input("Email Address", placeholder="user@example.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col1, col2 = st.columns(2)
            with col1:
                submit_button = st.form_submit_button("🔑 Login", use_container_width=True)
            with col2:
                demo_button = st.form_submit_button("👤 Demo User", use_container_width=True)
            
            if submit_button:
                if email and password:
                    try:
                        db = get_db_manager()
                        user = db.authenticate_user(email, password)
                        
                        if user:
                            st.session_state.user_authenticated = True
                            st.session_state.current_user = user
                            st.success(f"Welcome back, {user['name']}!")
                            st.rerun()
                        else:
                            st.error("Invalid email or password")
                    except Exception as e:
                        st.error(f"Login error: {str(e)}")
                else:
                    st.warning("Please enter both email and password")
            
            if demo_button:
                # Demo user for testing
                demo_user = {
                    'user_id': 1,
                    'name': 'Demo User',
                    'email': 'demo@example.com',
                    'phone': '+91 9999999999'
                }
                st.session_state.user_authenticated = True
                st.session_state.current_user = demo_user
                st.success(f"Welcome, {demo_user['name']}! (Demo Mode)")
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Registration link
        st.markdown("---")
        st.info("📝 Don't have an account? You can create one through the booking process.")
        
        # Demo instructions
        with st.expander("🔍 Demo Instructions"):
            st.markdown("""
            **For Testing Purposes:**
            - Click "Demo User" to login with test account
            - Or create a real account through the booking process
            - Demo mode shows sample booking data
            """)

def display_user_info():
    """Display current user information"""
    if st.session_state.current_user:
        user = st.session_state.current_user
        st.markdown('<div class="user-info">', unsafe_allow_html=True)
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"**👤 {user['name']}** ({user['email']})")
            if 'phone' in user:
                st.markdown(f"📱 {user['phone']}")
        
        with col2:
            if st.button("🚪 Logout", key="logout_btn"):
                st.session_state.user_authenticated = False
                st.session_state.current_user = None
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)

def display_booking_stats(bookings):
    """Display booking statistics"""
    if not bookings:
        return
    
    # Calculate stats
    total_bookings = len(bookings)
    confirmed_bookings = len([b for b in bookings if b.get('status') == 'confirmed'])
    pending_bookings = len([b for b in bookings if b.get('status') == 'pending'])
    cancelled_bookings = len([b for b in bookings if b.get('status') == 'cancelled'])
    
    total_spent = sum([float(b.get('total_amount', 0)) for b in bookings if b.get('status') == 'confirmed'])
    
    st.markdown('<div class="stats-container">', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Bookings", total_bookings)
    with col2:
        st.metric("Confirmed", confirmed_bookings, delta=None)
    with col3:
        st.metric("Pending", pending_bookings, delta=None)
    with col4:
        st.metric("Cancelled", cancelled_bookings, delta=None)
    with col5:
        st.metric("Total Spent", f"₹{total_spent:,.2f}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def get_status_icon(status):
    """Get icon for booking status"""
    status_icons = {
        'confirmed': '✅',
        'pending': '⏳',
        'cancelled': '❌',
        'refunded': '💰'
    }
    return status_icons.get(status, '❓')

def format_booking_card(booking):
    """Format a booking as a card"""
    status = booking.get('status', 'unknown')
    
    st.markdown(f'<div class="booking-card {status}">', unsafe_allow_html=True)
    
    # Header with reference and status
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f'<div class="booking-reference">{get_status_icon(status)} {booking.get("booking_reference", "N/A")}</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'<span class="booking-status status-{status}">{status}</span>', unsafe_allow_html=True)
    
    # Route information
    origin = booking.get('origin_stop', 'Unknown')
    destination = booking.get('destination_stop', 'Unknown')
    
    st.markdown(f"""
    <div class="route-info">
        <strong>{origin}</strong>
        <span class="route-arrow">→</span>
        <strong>{destination}</strong>
    </div>
    """, unsafe_allow_html=True)
    
    # Journey details
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"**Date:** {booking.get('departure_date', 'N/A')}")
    with col2:
        st.markdown(f"**Time:** {booking.get('departure_time', 'N/A')}")
    with col3:
        st.markdown(f"**Bus:** {booking.get('bus_number', 'N/A')}")
    with col4:
        st.markdown(f"**Amount:** ₹{booking.get('total_amount', 0)}")
    
    # Seat information
    if booking.get('seat_number'):
        st.markdown(f"**Seats:** {booking.get('seat_number', 'N/A')} ({booking.get('seat_class', 'Standard')})")
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("👁️ View Details", key=f"view_{booking.get('booking_id')}", use_container_width=True):
            st.session_state.selected_booking = booking.get('booking_id')
            st.rerun()
    
    with col2:
        if status == 'confirmed':
            if st.button("🖨️ Print Ticket", key=f"print_{booking.get('booking_id')}", use_container_width=True):
                display_printable_ticket(booking)
    
    with col3:
        if status in ['confirmed', 'pending']:
            if st.button("❌ Cancel", key=f"cancel_{booking.get('booking_id')}", use_container_width=True):
                st.session_state.show_cancel_dialog = True
                st.session_state.selected_booking = booking.get('booking_id')
                st.rerun()
    
    with col4:
        booking_date = booking.get('booking_date', '')
        if booking_date:
            try:
                if isinstance(booking_date, str):
                    booking_dt = datetime.fromisoformat(booking_date.replace('Z', '+00:00'))
                else:
                    booking_dt = booking_date
                st.markdown(f"**Booked:** {booking_dt.strftime('%d %b %Y')}")
            except:
                st.markdown(f"**Booked:** {booking_date}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_booking_details(booking_id):
    """Display detailed view of a booking"""
    try:
        db = get_db_manager()
        booking = db.get_booking_details(booking_id, st.session_state.current_user['user_id'])
        
        if not booking:
            st.error("Booking not found")
            return
        
        st.markdown("### 🎫 Booking Details")
        
        # Back button
        if st.button("⬅️ Back to Bookings"):
            st.session_state.selected_booking = None
            st.rerun()
        
        # Booking header
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"#### {get_status_icon(booking['status'])} {booking['booking_reference']}")
            st.markdown(f"**Route:** {booking['route_name']} ({booking['route_code']})")
        
        with col2:
            st.markdown(f'<span class="booking-status status-{booking["status"]}">{booking["status"]}</span>', unsafe_allow_html=True)
        
        # Journey Information
        st.markdown('<div class="ticket-details">', unsafe_allow_html=True)
        st.markdown("#### 🚌 Journey Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            **From:** {booking['origin_stop']}<br>
            **To:** {booking['destination_stop']}<br>
            **Distance:** {booking.get('total_distance_km', 'N/A')} km<br>
            **Duration:** {booking.get('estimated_duration_minutes', 'N/A')} minutes
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            **Departure Date:** {booking['departure_date']}<br>
            **Departure Time:** {booking['departure_time']}<br>
            **Arrival Time:** {booking['arrival_time']}<br>
            **Bus Number:** {booking['bus_number']} ({booking['bus_type']})
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Passenger & Seat Information
        if booking.get('seat_numbers') and booking['seat_numbers'][0]:
            st.markdown('<div class="ticket-details">', unsafe_allow_html=True)
            st.markdown("#### 👥 Passengers & Seats")
            
            seat_numbers = booking['seat_numbers'] if isinstance(booking['seat_numbers'], list) else [booking['seat_numbers']]
            passenger_names = booking.get('passenger_names', []) if booking.get('passenger_names') else []
            
            for i, seat in enumerate(seat_numbers):
                if seat:  # Only process non-null seats
                    passenger_name = passenger_names[i] if i < len(passenger_names) and passenger_names[i] else "N/A"
                    st.markdown(f"**Seat {seat}:** {passenger_name}")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Payment Information
        if booking.get('payment_reference'):
            st.markdown('<div class="ticket-details">', unsafe_allow_html=True)
            st.markdown("#### 💳 Payment Information")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                **Payment Reference:** {booking['payment_reference']}<br>
                **Method:** {booking.get('payment_method', 'N/A')}<br>
                **Gateway:** {booking.get('payment_gateway', 'N/A')}
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                **Amount:** ₹{booking['total_amount']}<br>
                **Status:** {booking.get('payment_status', 'N/A')}<br>
                **Date:** {booking.get('payment_date', 'N/A')}
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Cancellation Information
        if booking['status'] == 'cancelled' and booking.get('cancellation_reason'):
            st.markdown('<div class="ticket-details">', unsafe_allow_html=True)
            st.markdown("#### ❌ Cancellation Information")
            st.markdown(f"**Reason:** {booking['cancellation_reason']}")
            if booking.get('cancellation_date'):
                st.markdown(f"**Cancelled on:** {booking['cancellation_date']}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Action buttons
        st.markdown("#### Actions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if booking['status'] == 'confirmed':
                if st.button("🖨️ Print Ticket", use_container_width=True):
                    display_printable_ticket(booking)
        
        with col2:
            if booking['status'] in ['confirmed', 'pending']:
                if st.button("❌ Cancel Booking", use_container_width=True):
                    st.session_state.show_cancel_dialog = True
                    st.rerun()
        
        with col3:
            if st.button("📧 Email Ticket", use_container_width=True):
                st.info("Email functionality would be implemented here")
        
        # Handle cancellation dialog
        if st.session_state.show_cancel_dialog:
            display_cancellation_dialog(booking)
            
    except Exception as e:
        st.error(f"Error loading booking details: {str(e)}")

def display_cancellation_dialog(booking):
    """Display cancellation confirmation dialog"""
    st.markdown("---")
    st.markdown('<div class="cancel-dialog">', unsafe_allow_html=True)
    st.markdown("### ⚠️ Cancel Booking Confirmation")
    
    try:
        db = get_db_manager()
        can_cancel, reason = db.can_cancel_booking(booking['booking_id'], st.session_state.current_user['user_id'])
        
        if can_cancel:
            refund_amount, refund_policy = db.calculate_refund_amount(booking['booking_id'])
            
            st.warning(f"You are about to cancel booking **{booking['booking_reference']}**")
            st.info(f"**Cancellation Policy:** {reason}")
            
            st.markdown('<div class="refund-info">', unsafe_allow_html=True)
            st.markdown(f"**Refund Amount:** ₹{refund_amount}")
            st.markdown(f"**Policy:** {refund_policy}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            reason_input = st.text_area("Reason for cancellation (optional):", 
                                      placeholder="Please provide a reason for cancellation...")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("✅ Confirm Cancellation", type="primary", use_container_width=True):
                    try:
                        # Cancel the booking
                        success = db.cancel_booking(booking['booking_id'], reason_input)
                        
                        if success and refund_amount > 0:
                            # Process refund
                            refund = db.process_refund(booking['booking_id'], refund_amount, refund_policy)
                            st.success(f"Booking cancelled successfully! Refund of ₹{refund_amount} will be processed.")
                        else:
                            st.success("Booking cancelled successfully!")
                        
                        st.session_state.show_cancel_dialog = False
                        st.session_state.selected_booking = None
                        time.sleep(2)
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Error cancelling booking: {str(e)}")
            
            with col2:
                if st.button("❌ Keep Booking", use_container_width=True):
                    st.session_state.show_cancel_dialog = False
                    st.rerun()
        else:
            st.error(f"Cannot cancel this booking: {reason}")
            if st.button("Close", use_container_width=True):
                st.session_state.show_cancel_dialog = False
                st.rerun()
    
    except Exception as e:
        st.error(f"Error checking cancellation: {str(e)}")
        if st.button("Close", use_container_width=True):
            st.session_state.show_cancel_dialog = False
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_printable_ticket(booking):
    """Display printable ticket format"""
    st.markdown("---")
    st.markdown("### 🎫 Printable Ticket")
    
    # Generate ticket content
    ticket_content = f"""
========================================
        SMART BUS SYSTEM
        BOOKING CONFIRMATION
========================================

Booking Reference: {booking.get('booking_reference', 'N/A')}
Booking Date: {booking.get('booking_date', 'N/A')}
Status: {booking.get('status', 'N/A').upper()}

----------------------------------------
           JOURNEY DETAILS
----------------------------------------
Route: {booking.get('route_name', 'N/A')} ({booking.get('route_code', 'N/A')})
From: {booking.get('origin_stop', 'N/A')}
To: {booking.get('destination_stop', 'N/A')}

Date: {booking.get('departure_date', 'N/A')}
Departure: {booking.get('departure_time', 'N/A')}
Arrival: {booking.get('arrival_time', 'N/A')}
Bus Number: {booking.get('bus_number', 'N/A')}

----------------------------------------
         PASSENGER DETAILS
----------------------------------------
"""
    
    # Add seat and passenger information
    if booking.get('seat_numbers'):
        seat_numbers = booking['seat_numbers'] if isinstance(booking['seat_numbers'], list) else [booking['seat_numbers']]
        passenger_names = booking.get('passenger_names', []) if booking.get('passenger_names') else []
        
        for i, seat in enumerate(seat_numbers):
            if seat:
                passenger_name = passenger_names[i] if i < len(passenger_names) and passenger_names[i] else "Passenger"
                ticket_content += f"Seat {seat}: {passenger_name}\n"
    
    ticket_content += f"""
----------------------------------------
         PAYMENT DETAILS
----------------------------------------
Total Amount: ₹{booking.get('total_amount', 0)}
Payment Method: {booking.get('payment_method', 'N/A')}
Payment Reference: {booking.get('payment_reference', 'N/A')}

----------------------------------------
         IMPORTANT NOTES
----------------------------------------
* Please carry valid ID proof during travel
* Report to boarding point 15 minutes early
* This ticket is non-transferable
* For support: contact@smartbus.com

Generated on: {datetime.now().strftime('%d %B %Y at %H:%M')}
========================================
"""
    
    st.markdown(f'<div class="ticket-print">{ticket_content}</div>', unsafe_allow_html=True)
    
    # Download button
    b64 = base64.b64encode(ticket_content.encode()).decode()
    href = f'<a href="data:text/plain;base64,{b64}" download="ticket_{booking.get("booking_reference", "unknown")}.txt">💾 Download Ticket</a>'
    st.markdown(href, unsafe_allow_html=True)

def main():
    init_session_state()
    
    # Main header
    st.markdown('<div class="booking-header">', unsafe_allow_html=True)
    st.title("🎟️ My Bookings")
    st.markdown("### Manage your bus bookings and tickets")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Check authentication
    if not st.session_state.user_authenticated:
        user_login()
        return
    
    # Display user info
    display_user_info()
    
    # Handle detailed booking view
    if st.session_state.selected_booking:
        display_booking_details(st.session_state.selected_booking)
        return
    
    # Search and filters
    st.markdown('<div class="search-container">', unsafe_allow_html=True)
    st.markdown("#### 🔍 Search & Filter Bookings")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        search_term = st.text_input(
            "Search bookings",
            value=st.session_state.search_term,
            placeholder="Search by booking reference, route, date...",
            key="search_input"
        )
        if search_term != st.session_state.search_term:
            st.session_state.search_term = search_term
            st.session_state.current_page = 1
    
    with col2:
        filter_option = st.selectbox(
            "Filter by Status",
            options=['all', 'confirmed', 'pending', 'cancelled'],
            index=['all', 'confirmed', 'pending', 'cancelled'].index(st.session_state.bookings_filter),
            key="filter_select"
        )
        if filter_option != st.session_state.bookings_filter:
            st.session_state.bookings_filter = filter_option
            st.session_state.current_page = 1
    
    with col3:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Load and display bookings
    try:
        db = get_db_manager()
        
        # Get bookings based on search and filter
        if st.session_state.search_term:
            bookings = db.search_user_bookings(
                st.session_state.current_user['user_id'], 
                st.session_state.search_term
            )
        else:
            status_filter = None if st.session_state.bookings_filter == 'all' else st.session_state.bookings_filter
            bookings = db.get_user_bookings(
                st.session_state.current_user['user_id'],
                status=status_filter,
                limit=10,
                offset=(st.session_state.current_page - 1) * 10
            )
        
        # Display stats
        display_booking_stats(bookings)
        
        # Display bookings
        if bookings:
            st.markdown(f"### 📋 Your Bookings ({len(bookings)} found)")
            
            for booking in bookings:
                format_booking_card(booking)
            
            # Pagination (simple)
            if len(bookings) == 10:  # If full page, show next button
                col1, col2, col3 = st.columns([1, 1, 1])
                
                with col1:
                    if st.session_state.current_page > 1:
                        if st.button("⬅️ Previous"):
                            st.session_state.current_page -= 1
                            st.rerun()
                
                with col2:
                    st.markdown(f"**Page {st.session_state.current_page}**")
                
                with col3:
                    if st.button("Next ➡️"):
                        st.session_state.current_page += 1
                        st.rerun()
        else:
            st.markdown('<div class="no-bookings">', unsafe_allow_html=True)
            st.markdown("### 😔 No bookings found")
            if st.session_state.search_term or st.session_state.bookings_filter != 'all':
                st.markdown("Try adjusting your search terms or filters.")
            else:
                st.markdown("You haven't made any bookings yet.")
                if st.button("🎫 Book Your First Ticket", use_container_width=True):
                    st.switch_page("pages/6_Book_Tickets.py")
            st.markdown('</div>', unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"Error loading bookings: {str(e)}")
        with st.expander("Error Details"):
            st.text(str(e))
    
    # Quick actions
    st.markdown("---")
    st.markdown("#### 🚀 Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🎫 Book New Ticket", use_container_width=True):
            st.switch_page("pages/6_Book_Tickets.py")
    
    with col2:
        if st.button("🗺️ Track Live Buses", use_container_width=True):
            st.switch_page("pages/3_Dashboard.py")
    
    with col3:
        if st.button("💳 Payment History", use_container_width=True):
            st.info("Payment history feature would be implemented here")
    
    with col4:
        if st.button("📞 Support", use_container_width=True):
            st.switch_page("pages/5_Contact.py")

if __name__ == "__main__":
    main()