import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date
import time
import uuid
from decimal import Decimal
import sys
import os

# Add the utils directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from utils.database_enhanced import DatabaseManager

st.set_page_config(
    page_title="Book Tickets - Smart Bus Optimization System",
    page_icon="🎫",
    layout="wide"
)

# Custom CSS for booking interface
st.markdown("""
<style>
    .booking-header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 0.5rem;
        color: white;
        margin-bottom: 2rem;
    }
    .step-indicator {
        display: flex;
        justify-content: space-between;
        margin: 1rem 0;
        padding: 1rem;
        background: #f8f9fa;
        border-radius: 0.5rem;
    }
    .step-item {
        flex: 1;
        text-align: center;
        padding: 0.5rem;
        border-radius: 0.3rem;
        font-weight: bold;
    }
    .step-active {
        background: #28a745;
        color: white;
    }
    .step-completed {
        background: #6c757d;
        color: white;
    }
    .step-pending {
        background: #e9ecef;
        color: #6c757d;
    }
    .seat-map {
        max-width: 800px;
        margin: 0 auto;
    }
    .seat {
        width: 40px;
        height: 40px;
        margin: 2px;
        border-radius: 5px;
        display: inline-block;
        text-align: center;
        line-height: 40px;
        font-size: 12px;
        font-weight: bold;
        cursor: pointer;
        border: 2px solid #ddd;
    }
    .seat-available {
        background: #28a745;
        color: white;
        border-color: #28a745;
    }
    .seat-selected {
        background: #007bff;
        color: white;
        border-color: #007bff;
    }
    .seat-booked {
        background: #dc3545;
        color: white;
        border-color: #dc3545;
        cursor: not-allowed;
    }
    .seat-legend {
        display: flex;
        justify-content: center;
        gap: 20px;
        margin: 1rem 0;
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 5px;
    }
    .booking-summary {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
    }
    .price-breakdown {
        background: white;
        padding: 1rem;
        border-radius: 0.3rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database manager with error handling
@st.cache_resource
def get_db_manager():
    try:
        db_manager = DatabaseManager()
        # Test the connection immediately
        import os
        import psycopg2
        conn = psycopg2.connect(os.getenv('DATABASE_URL'))
        conn.close()
        return db_manager
    except Exception as e:
        st.error(f"🔴 Database connection failed: {str(e)}")
        st.info("Please contact system administrator or try refreshing the page.")
        st.stop()

def check_database_health():
    """Check if database is accessible and display status"""
    try:
        db = get_db_manager()
        # Try a simple operation
        stops = db.get_all_bus_stops()
        return True
    except Exception as e:
        st.error("🔴 **Database Connection Error**")
        st.write(f"Unable to connect to the database: {str(e)}")
        st.info("📧 Please contact support or try again later.")
        with st.expander("Technical Details"):
            st.code(f"Error: {str(e)}")
        return False

# Initialize session state
def init_session_state():
    """Initialize all session state variables for booking process"""
    if 'booking_step' not in st.session_state:
        st.session_state.booking_step = 1
    
    if 'selected_route' not in st.session_state:
        st.session_state.selected_route = None
    
    if 'selected_date' not in st.session_state:
        st.session_state.selected_date = datetime.now().date() + timedelta(days=1)
    
    if 'selected_schedule' not in st.session_state:
        st.session_state.selected_schedule = None
    
    if 'selected_seats' not in st.session_state:
        st.session_state.selected_seats = []
    
    if 'passenger_info' not in st.session_state:
        st.session_state.passenger_info = []
    
    if 'booking_summary' not in st.session_state:
        st.session_state.booking_summary = {}
    
    if 'current_booking_id' not in st.session_state:
        st.session_state.current_booking_id = None

def display_step_indicator():
    """Display the booking process step indicator"""
    steps = [
        "1. Route & Date",
        "2. Schedule",
        "3. Seats",
        "4. Passengers",
        "5. Summary"
    ]
    
    step_html = '<div class="step-indicator">'
    for i, step in enumerate(steps, 1):
        if i < st.session_state.booking_step:
            step_class = "step-item step-completed"
        elif i == st.session_state.booking_step:
            step_class = "step-item step-active"
        else:
            step_class = "step-item step-pending"
        
        step_html += f'<div class="{step_class}">{step}</div>'
    
    step_html += '</div>'
    st.markdown(step_html, unsafe_allow_html=True)

def route_and_date_selection():
    """Step 1: Route and Date Selection"""
    st.markdown("### 🗺️ Select Route and Travel Date")
    
    try:
        db = get_db_manager()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Search Routes")
            
            # Get all bus stops for dropdowns
            stops = db.get_all_bus_stops()
            stop_names = [stop['stop_name'] for stop in stops]
            
            origin = st.selectbox(
                "From (Origin)",
                options=[""] + stop_names,
                index=0,
                key="origin_select"
            )
            
            destination = st.selectbox(
                "To (Destination)", 
                options=[""] + stop_names,
                index=0,
                key="destination_select"
            )
            
            # Search routes
            if origin and destination and origin != destination:
                routes = db.search_routes(origin=origin, destination=destination)
                
                if routes:
                    st.success(f"Found {len(routes)} routes from {origin} to {destination}")
                    
                    # Display route options
                    route_options = []
                    for route in routes:
                        route_display = f"{route['route_name']} ({route['route_code']}) - ₹{route['base_fare']} | {route['estimated_duration_minutes']} min | {route['daily_schedules']} daily schedules"
                        route_options.append(route_display)
                    
                    selected_route_index = st.selectbox(
                        "Select Route",
                        options=range(len(route_options)),
                        format_func=lambda x: route_options[x],
                        key="route_select"
                    )
                    
                    if selected_route_index is not None:
                        st.session_state.selected_route = routes[selected_route_index]
                        
                        # Show route details
                        with st.expander("Route Details", expanded=True):
                            route = st.session_state.selected_route
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Distance", f"{route['total_distance_km']} km")
                            with col2:
                                st.metric("Duration", f"{route['estimated_duration_minutes']} min")
                            with col3:
                                st.metric("Base Fare", f"₹{route['base_fare']}")
                            
                            if route['description']:
                                st.write(f"**Description:** {route['description']}")
                
                else:
                    st.warning(f"No routes found from {origin} to {destination}")
            
            elif origin and destination and origin == destination:
                st.error("Origin and destination cannot be the same")
        
        with col2:
            st.markdown("#### Select Travel Date")
            
            # Date selection with constraints
            min_date = datetime.now().date() + timedelta(days=1)
            max_date = datetime.now().date() + timedelta(days=30)
            
            selected_date = st.date_input(
                "Travel Date",
                value=st.session_state.selected_date,
                min_value=min_date,
                max_value=max_date,
                key="date_select"
            )
            
            st.session_state.selected_date = selected_date
            
            # Show date selection info
            st.info(f"**Selected Date:** {selected_date.strftime('%A, %B %d, %Y')}")
            
            # Check seat availability for selected date (if route is selected)
            if st.session_state.selected_route:
                try:
                    schedules = db.get_route_schedules_with_seats(
                        st.session_state.selected_route['route_id'], 
                        selected_date
                    )
                    
                    if schedules:
                        total_seats = sum(schedule.get('total_seats', 0) for schedule in schedules)
                        available_seats = sum(schedule.get('available_seats', 0) for schedule in schedules)
                        
                        st.success(f"✅ {len(schedules)} schedules available")
                        st.metric("Total Available Seats", f"{available_seats}/{total_seats}")
                        
                        if available_seats > 0:
                            availability_percentage = (available_seats / total_seats) * 100 if total_seats > 0 else 0
                            
                            if availability_percentage > 50:
                                st.success("🟢 Good availability")
                            elif availability_percentage > 20:
                                st.warning("🟡 Limited availability")
                            else:
                                st.error("🔴 Very limited availability")
                    else:
                        st.warning("No schedules available for selected date")
                        
                except Exception as e:
                    st.error(f"Error checking availability: {str(e)}")
        
        # Navigation
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            if st.session_state.selected_route and st.session_state.selected_date:
                if st.button("Next: Select Schedule ➡️", use_container_width=True):
                    st.session_state.booking_step = 2
                    st.rerun()
        
        with col3:
            if st.button("🏠 Back to Home", use_container_width=True):
                st.switch_page("app.py")
                
    except Exception as e:
        st.error(f"Error in route selection: {str(e)}")

def schedule_selection():
    """Step 2: Schedule Selection"""
    st.markdown("### 🚌 Select Bus Schedule")
    
    if not st.session_state.selected_route:
        st.error("Please select a route first")
        return
    
    try:
        db = get_db_manager()
        route = st.session_state.selected_route
        travel_date = st.session_state.selected_date
        
        # Display selected route info
        st.info(f"**Route:** {route['route_name']} | **Date:** {travel_date.strftime('%A, %B %d, %Y')}")
        
        # Get schedules with seat availability
        schedules = db.get_route_schedules_with_seats(route['route_id'], travel_date)
        
        if schedules:
            st.markdown(f"#### Available Schedules ({len(schedules)} found)")
            
            # Display schedules in a more appealing format
            for i, schedule in enumerate(schedules):
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 2, 1])
                    
                    with col1:
                        st.markdown(f"**{schedule['departure_time']}** → **{schedule['arrival_time']}**")
                        st.caption(f"Duration: {schedule['estimated_duration_minutes']} min")
                    
                    with col2:
                        st.markdown(f"**Bus:** {schedule['bus_number']}")
                        st.caption(f"Type: {schedule['bus_type']}")
                    
                    with col3:
                        available = schedule.get('available_seats', 0)
                        total = schedule.get('total_seats', 0)
                        
                        if available > 0:
                            st.success(f"**{available}/{total}** seats")
                            occupancy = ((total - available) / total) * 100 if total > 0 else 0
                            st.progress(occupancy / 100)
                        else:
                            st.error("**FULL**")
                    
                    with col4:
                        min_price = schedule.get('min_price', route['base_fare'])
                        max_price = schedule.get('max_price', route['base_fare'])
                        
                        if min_price == max_price:
                            st.markdown(f"**₹{min_price}**")
                        else:
                            st.markdown(f"**₹{min_price} - ₹{max_price}**")
                        
                        st.caption(f"Type: {schedule.get('schedule_type', 'regular').title()}")
                    
                    with col5:
                        if available > 0:
                            if st.button("Select", key=f"select_schedule_{i}", use_container_width=True):
                                st.session_state.selected_schedule = schedule
                                st.session_state.booking_step = 3
                                st.rerun()
                        else:
                            st.button("Full", disabled=True, use_container_width=True)
                
                st.markdown("---")
        
        else:
            st.warning("No schedules available for the selected route and date.")
            st.info("Please try selecting a different date or route.")
        
        # Navigation
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Back to Route Selection", use_container_width=True):
                st.session_state.booking_step = 1
                st.rerun()
        
        with col3:
            if st.button("🏠 Back to Home", use_container_width=True):
                st.switch_page("app.py")
                
    except Exception as e:
        st.error(f"Error loading schedules: {str(e)}")

def seat_selection():
    """Step 3: Seat Selection"""
    st.markdown("### 💺 Select Your Seats")
    
    if not st.session_state.selected_schedule:
        st.error("Please select a schedule first")
        return
    
    try:
        db = get_db_manager()
        schedule = st.session_state.selected_schedule
        travel_date = st.session_state.selected_date
        
        # Display schedule info
        st.info(f"**Bus:** {schedule['bus_number']} | **Departure:** {schedule['departure_time']} | **Date:** {travel_date.strftime('%B %d, %Y')}")
        
        # Get available seats
        seats = db.get_available_seats(schedule['schedule_id'], travel_date)
        
        if not seats:
            # Initialize seats if not created
            seat_count = db.initialize_schedule_seats(schedule['schedule_id'], travel_date)
            if seat_count > 0:
                st.success(f"Initialized {seat_count} seats for this schedule")
                seats = db.get_available_seats(schedule['schedule_id'], travel_date)
            else:
                st.error("Unable to initialize seats for this schedule")
                return
        
        # Organize seats by row for display
        seats_by_row = {}
        for seat in seats:
            row = seat['row_number']
            if row not in seats_by_row:
                seats_by_row[row] = []
            seats_by_row[row].append(seat)
        
        # Sort seats in each row by seat number
        for row in seats_by_row:
            seats_by_row[row].sort(key=lambda x: x['seat_number'])
        
        # Seat selection interface
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### Select Seats")
            
            # Seat legend
            st.markdown("""
            <div class="seat-legend">
                <div class="legend-item">
                    <div class="seat seat-available">AV</div>
                    <span>Available</span>
                </div>
                <div class="legend-item">
                    <div class="seat seat-selected">SE</div>
                    <span>Selected</span>
                </div>
                <div class="legend-item">
                    <div class="seat seat-booked">BO</div>
                    <span>Booked</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Display seat map
            seat_map_container = st.container()
            
            with seat_map_container:
                # Create seat map buttons
                max_seats_per_row = max(len(seats_by_row[row]) for row in seats_by_row) if seats_by_row else 4
                
                for row_num in sorted(seats_by_row.keys()):
                    st.markdown(f"**Row {row_num}**")
                    
                    # Create columns for seats in this row
                    row_seats = seats_by_row[row_num]
                    cols = st.columns(len(row_seats) + 1)  # +1 for row number
                    
                    for i, seat in enumerate(row_seats):
                        with cols[i]:
                            seat_id = seat['schedule_seat_id']
                            seat_number = seat['seat_number']
                            is_selected = seat_id in [s['schedule_seat_id'] for s in st.session_state.selected_seats]
                            
                            # Determine seat status and style
                            if seat['status'] == 'booked':
                                button_label = f"❌ {seat_number}"
                                disabled = True
                            elif is_selected:
                                button_label = f"✅ {seat_number}"
                                disabled = False
                            else:
                                button_label = f"🪑 {seat_number}"
                                disabled = False
                            
                            # Seat button with pricing info
                            seat_price = seat['seat_price']
                            button_help = f"Seat {seat_number} - ₹{seat_price} ({seat['seat_class']} class, {seat['seat_position']})"
                            
                            if disabled:
                                st.button(button_label, disabled=True, help="Seat already booked", key=f"seat_{seat_id}")
                            else:
                                if st.button(button_label, help=button_help, key=f"seat_{seat_id}"):
                                    if is_selected:
                                        # Remove seat from selection
                                        st.session_state.selected_seats = [
                                            s for s in st.session_state.selected_seats 
                                            if s['schedule_seat_id'] != seat_id
                                        ]
                                    else:
                                        # Add seat to selection
                                        st.session_state.selected_seats.append(seat)
                                    st.rerun()
                    
                    st.markdown("---")
        
        with col2:
            st.markdown("#### Selected Seats")
            
            if st.session_state.selected_seats:
                total_price = 0
                
                for seat in st.session_state.selected_seats:
                    st.success(f"**Seat {seat['seat_number']}**")
                    st.write(f"Class: {seat['seat_class'].title()}")
                    st.write(f"Position: {seat['seat_position'].title()}")
                    st.write(f"Price: ₹{seat['seat_price']}")
                    total_price += float(seat['seat_price'])
                    
                    if seat.get('is_accessible'):
                        st.info("♿ Wheelchair accessible")
                    
                    st.markdown("---")
                
                st.markdown(f"### **Total: ₹{total_price:.2f}**")
                
                # Passenger count validation
                seat_count = len(st.session_state.selected_seats)
                st.info(f"Selected {seat_count} seat{'s' if seat_count != 1 else ''}")
                
            else:
                st.info("No seats selected. Click on available seats above to select them.")
        
        # Navigation
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Back to Schedules", use_container_width=True):
                st.session_state.booking_step = 2
                st.rerun()
        
        with col2:
            if st.session_state.selected_seats:
                if st.button("Next: Passenger Details ➡️", use_container_width=True):
                    st.session_state.booking_step = 4
                    st.rerun()
        
        with col3:
            if st.button("🏠 Back to Home", use_container_width=True):
                st.switch_page("app.py")
                
    except Exception as e:
        st.error(f"Error in seat selection: {str(e)}")

def passenger_information():
    """Step 4: Passenger Information"""
    st.markdown("### 👥 Passenger Information")
    
    if not st.session_state.selected_seats:
        st.error("Please select seats first")
        return
    
    seat_count = len(st.session_state.selected_seats)
    st.info(f"Enter details for {seat_count} passenger{'s' if seat_count != 1 else ''}")
    
    # Initialize passenger info if not exists
    if len(st.session_state.passenger_info) != seat_count:
        st.session_state.passenger_info = [{}] * seat_count
    
    # Passenger information forms
    for i in range(seat_count):
        seat = st.session_state.selected_seats[i]
        
        with st.expander(f"Passenger {i+1} - Seat {seat['seat_number']}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input(
                    "Full Name*",
                    value=st.session_state.passenger_info[i].get('name', ''),
                    key=f"passenger_name_{i}",
                    placeholder="Enter full name as per ID"
                )
                
                age = st.number_input(
                    "Age*",
                    min_value=1,
                    max_value=120,
                    value=st.session_state.passenger_info[i].get('age', 25),
                    key=f"passenger_age_{i}"
                )
                
                phone = st.text_input(
                    "Phone Number*" if i == 0 else "Phone Number",
                    value=st.session_state.passenger_info[i].get('phone', ''),
                    key=f"passenger_phone_{i}",
                    placeholder="+91XXXXXXXXXX",
                    help="Required for primary passenger"
                )
            
            with col2:
                gender = st.selectbox(
                    "Gender*",
                    options=["male", "female", "other"],
                    index=["male", "female", "other"].index(st.session_state.passenger_info[i].get('gender', 'male')),
                    key=f"passenger_gender_{i}"
                )
                
                id_type = st.selectbox(
                    "ID Type",
                    options=["Aadhaar", "PAN", "Passport", "Driving License", "Voter ID"],
                    index=0,
                    key=f"passenger_id_type_{i}"
                )
                
                id_number = st.text_input(
                    "ID Number",
                    value=st.session_state.passenger_info[i].get('id_number', ''),
                    key=f"passenger_id_number_{i}",
                    placeholder="Enter ID number"
                )
            
            # Special requirements
            special_requirements = st.text_area(
                "Special Requirements",
                value=st.session_state.passenger_info[i].get('special_requirements', ''),
                key=f"passenger_special_{i}",
                placeholder="Any special needs, medical conditions, etc."
            )
            
            # Update session state
            st.session_state.passenger_info[i] = {
                'name': name,
                'age': age,
                'gender': gender,
                'phone': phone,
                'id_type': id_type,
                'id_number': id_number,
                'special_requirements': special_requirements
            }
    
    # Contact information (for primary passenger)
    st.markdown("---")
    st.markdown("#### Contact Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        email = st.text_input(
            "Email Address*",
            value=st.session_state.passenger_info[0].get('email', ''),
            key="contact_email",
            placeholder="your.email@example.com"
        )
        
        emergency_contact = st.text_input(
            "Emergency Contact",
            value=st.session_state.passenger_info[0].get('emergency_contact', ''),
            key="emergency_contact",
            placeholder="Emergency contact number"
        )
    
    with col2:
        emergency_name = st.text_input(
            "Emergency Contact Name",
            value=st.session_state.passenger_info[0].get('emergency_name', ''),
            key="emergency_name",
            placeholder="Emergency contact person name"
        )
        
        address = st.text_area(
            "Address",
            value=st.session_state.passenger_info[0].get('address', ''),
            key="passenger_address",
            placeholder="Full address for communication"
        )
    
    # Update primary passenger contact info
    st.session_state.passenger_info[0].update({
        'email': email,
        'emergency_contact': emergency_contact,
        'emergency_name': emergency_name,
        'address': address
    })
    
    # Validation
    all_required_filled = True
    error_messages = []
    
    for i, passenger in enumerate(st.session_state.passenger_info):
        if not passenger.get('name'):
            error_messages.append(f"Name is required for passenger {i+1}")
            all_required_filled = False
        
        if i == 0:  # Primary passenger
            if not passenger.get('phone'):
                error_messages.append("Phone number is required for primary passenger")
                all_required_filled = False
            if not passenger.get('email'):
                error_messages.append("Email is required for primary passenger")
                all_required_filled = False
    
    if error_messages:
        for msg in error_messages:
            st.error(msg)
    
    # Navigation
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("⬅️ Back to Seat Selection", use_container_width=True):
            st.session_state.booking_step = 3
            st.rerun()
    
    with col2:
        if all_required_filled:
            if st.button("Next: Review Booking ➡️", use_container_width=True):
                st.session_state.booking_step = 5
                st.rerun()
        else:
            st.button("Complete Required Fields", disabled=True, use_container_width=True)
    
    with col3:
        if st.button("🏠 Back to Home", use_container_width=True):
            st.switch_page("app.py")

def booking_summary():
    """Step 5: Booking Summary and Confirmation"""
    st.markdown("### 📋 Booking Summary")
    
    if not all([st.session_state.selected_route, st.session_state.selected_schedule, 
                st.session_state.selected_seats, st.session_state.passenger_info]):
        st.error("Please complete all previous steps")
        return
    
    try:
        route = st.session_state.selected_route
        schedule = st.session_state.selected_schedule
        seats = st.session_state.selected_seats
        passengers = st.session_state.passenger_info
        travel_date = st.session_state.selected_date
        
        # Booking Summary
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Journey Details
            st.markdown("#### 🚌 Journey Details")
            
            journey_details = {
                "Route": f"{route['route_name']} ({route['route_code']})",
                "From": route['origin_stop'],
                "To": route['destination_stop'],
                "Date": travel_date.strftime('%A, %B %d, %Y'),
                "Departure": str(schedule['departure_time']),
                "Arrival": str(schedule['arrival_time']),
                "Bus Number": schedule['bus_number'],
                "Bus Type": schedule['bus_type'],
                "Duration": f"{route['estimated_duration_minutes']} minutes"
            }
            
            for key, value in journey_details.items():
                st.write(f"**{key}:** {value}")
            
            st.markdown("---")
            
            # Passenger Details
            st.markdown("#### 👥 Passenger Details")
            
            for i, (seat, passenger) in enumerate(zip(seats, passengers)):
                with st.expander(f"Passenger {i+1} - Seat {seat['seat_number']}", expanded=False):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Name:** {passenger['name']}")
                        st.write(f"**Age:** {passenger['age']}")
                        st.write(f"**Gender:** {passenger['gender'].title()}")
                    
                    with col2:
                        st.write(f"**Seat:** {seat['seat_number']} ({seat['seat_class']})")
                        st.write(f"**Position:** {seat['seat_position'].title()}")
                        st.write(f"**Price:** ₹{seat['seat_price']}")
                    
                    if passenger.get('phone'):
                        st.write(f"**Phone:** {passenger['phone']}")
                    if passenger.get('id_number'):
                        st.write(f"**ID:** {passenger['id_type']} - {passenger['id_number']}")
            
            # Contact Information
            primary_passenger = passengers[0]
            if primary_passenger.get('email'):
                st.markdown("#### 📧 Contact Information")
                st.write(f"**Email:** {primary_passenger['email']}")
                if primary_passenger.get('emergency_contact'):
                    st.write(f"**Emergency Contact:** {primary_passenger['emergency_name']} - {primary_passenger['emergency_contact']}")
        
        with col2:
            # Price Breakdown
            st.markdown("#### 💰 Price Breakdown")
            
            with st.container():
                seat_total = sum(float(seat['seat_price']) for seat in seats)
                
                # Calculate taxes and fees
                convenience_fee = seat_total * 0.02  # 2% convenience fee
                service_tax = seat_total * 0.05     # 5% service tax
                
                total_amount = seat_total + convenience_fee + service_tax
                
                # Display breakdown
                st.markdown('<div class="price-breakdown">', unsafe_allow_html=True)
                
                st.write(f"**Seat Charges:** ₹{seat_total:.2f}")
                st.write(f"**Convenience Fee (2%):** ₹{convenience_fee:.2f}")
                st.write(f"**Service Tax (5%):** ₹{service_tax:.2f}")
                st.markdown("---")
                st.markdown(f"### **Total Amount:** ₹{total_amount:.2f}")
                
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Booking terms
                st.markdown("#### 📜 Booking Terms")
                st.markdown("""
                - Tickets are non-refundable
                - Cancellation allowed up to 2 hours before departure
                - Carry valid ID proof while traveling
                - Report to departure point 15 minutes early
                - SMS/Email confirmation will be sent
                """)
        
        # Store booking summary for processing
        st.session_state.booking_summary = {
            'route': route,
            'schedule': schedule,
            'seats': seats,
            'passengers': passengers,
            'travel_date': travel_date,
            'pricing': {
                'seat_total': seat_total,
                'convenience_fee': convenience_fee,
                'service_tax': service_tax,
                'total_amount': total_amount
            }
        }
        
        # Confirmation and Payment
        st.markdown("---")
        st.markdown("#### 💳 Payment & Confirmation")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Back to Passenger Details", use_container_width=True):
                st.session_state.booking_step = 4
                st.rerun()
        
        with col2:
            # Terms and conditions checkbox
            terms_accepted = st.checkbox("I accept the terms and conditions", key="terms_checkbox")
        
        with col3:
            if terms_accepted:
                if st.button("🎫 Confirm Booking", use_container_width=True):
                    # Process booking
                    process_booking_confirmation()
            else:
                st.button("Accept Terms to Continue", disabled=True, use_container_width=True)
                
    except Exception as e:
        st.error(f"Error in booking summary: {str(e)}")

def process_booking_confirmation():
    """Process the final booking confirmation"""
    try:
        db = get_db_manager()
        booking_data = st.session_state.booking_summary
        
        with st.spinner("Processing your booking..."):
            # Create booking with seat assignments
            passenger_details = [
                {
                    'name': p['name'],
                    'age': p['age'],
                    'gender': p['gender'],
                    'phone': p.get('phone', ''),
                    'id_type': p.get('id_type', ''),
                    'id_number': p.get('id_number', ''),
                    'special_requirements': p.get('special_requirements', '')
                }
                for p in booking_data['passengers']
            ]
            
            seat_assignments = [
                {
                    'schedule_seat_id': seat['schedule_seat_id'],
                    'passenger_name': passenger['name'],
                    'passenger_age': passenger['age'],
                    'passenger_gender': passenger['gender']
                }
                for seat, passenger in zip(booking_data['seats'], booking_data['passengers'])
            ]
            
            # Create booking with correct parameters
            # Generate a ticket ID for demonstration (in production this would come from ticket selection)
            ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
            seat_numbers = [seat['seat_number'] for seat in booking_data['seats']]
            special_requests = booking_data.get('special_requests', None)
            
            # For demo purposes, use user_id = 1 (in production this would come from authentication)
            demo_user_id = 1
            
            booking_result = db.create_booking_with_seats(
                user_id=demo_user_id,
                ticket_id=ticket_id,
                seat_numbers=seat_numbers,
                passenger_details=passenger_details,
                special_requests=special_requests
            )
            
            if booking_result:
                booking_id = booking_result['booking_id']
                st.session_state.current_booking_id = booking_id
                
                # Booking created successfully - redirect to payment page
                st.success("✅ Booking created successfully! Redirecting to payment...")
                
                # Small delay to show success message
                time.sleep(1)
                
                # Redirect to payment page
                st.switch_page("pages/7_Payment.py")
                
            else:
                st.error("Booking creation failed. Please try again.")
                
    except Exception as e:
        st.error(f"Booking confirmation failed: {str(e)}")

def main():
    """Main booking page function"""
    
    # Initialize session state
    init_session_state()
    
    # Header
    st.markdown("""
    <div class="booking-header">
        <h1>🎫 Book Your Bus Tickets</h1>
        <p>Smart Bus Optimization System - Fast, Easy, Reliable</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check database health before proceeding
    if not check_database_health():
        st.stop()
    
    # Step indicator
    display_step_indicator()
    
    # Route based on current step
    if st.session_state.booking_step == 1:
        route_and_date_selection()
    elif st.session_state.booking_step == 2:
        schedule_selection()
    elif st.session_state.booking_step == 3:
        seat_selection()
    elif st.session_state.booking_step == 4:
        passenger_information()
    elif st.session_state.booking_step == 5:
        booking_summary()
    
    # Footer navigation
    st.markdown("---")
    st.markdown("### 🚀 Quick Navigation")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🎟️ My Bookings", use_container_width=True, key="footer_my_bookings"):
            st.switch_page("pages/8_My_Bookings.py")
    
    with col2:
        if st.button("🗺️ Live Tracking", use_container_width=True, key="footer_tracking"):
            st.switch_page("pages/3_Dashboard.py")
    
    with col3:
        if st.button("📞 Support", use_container_width=True, key="footer_support"):
            st.switch_page("pages/5_Contact.py")
    
    with col4:
        if st.button("🏠 Home", use_container_width=True, key="footer_home"):
            st.switch_page("app.py")
    
    st.markdown("---")
    st.markdown("**Need Help?** Contact our customer support at +91-8888888888 or support@smartbus.com")

if __name__ == "__main__":
    main()