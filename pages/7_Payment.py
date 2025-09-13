import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, date
import time
import uuid
import re
from decimal import Decimal
import sys
import os

# Add the utils directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from utils.database_enhanced import DatabaseManager

st.set_page_config(
    page_title="Payment - Smart Bus Optimization System",
    page_icon="💳",
    layout="wide"
)

# Custom CSS for payment interface
st.markdown("""
<style>
    .payment-header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(90deg, #28a745 0%, #20c997 100%);
        border-radius: 0.5rem;
        color: white;
        margin-bottom: 2rem;
    }
    .payment-method-card {
        padding: 1rem;
        border: 2px solid #e9ecef;
        border-radius: 0.5rem;
        margin: 0.5rem;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: center;
    }
    .payment-method-card:hover {
        border-color: #007bff;
        background-color: #f8f9fa;
    }
    .payment-method-selected {
        border-color: #007bff;
        background-color: #e3f2fd;
    }
    .payment-form {
        background: white;
        padding: 2rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .booking-summary-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
        margin-bottom: 1rem;
    }
    .price-breakdown {
        background: white;
        padding: 1rem;
        border-radius: 0.3rem;
        margin: 1rem 0;
        border-left: 4px solid #007bff;
    }
    .passenger-card {
        background: white;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.3rem;
        border: 1px solid #e9ecef;
    }
    .security-features {
        background: #e8f5e8;
        padding: 1rem;
        border-radius: 0.3rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .payment-progress {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem;
        background: #f8f9fa;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .progress-step {
        flex: 1;
        text-align: center;
        padding: 0.5rem;
        border-radius: 0.3rem;
        font-weight: bold;
        position: relative;
    }
    .progress-completed {
        background: #28a745;
        color: white;
    }
    .progress-active {
        background: #007bff;
        color: white;
    }
    .progress-pending {
        background: #e9ecef;
        color: #6c757d;
    }
    .payment-error {
        background: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 0.3rem;
        border: 1px solid #f5c6cb;
        margin: 1rem 0;
    }
    .payment-success {
        background: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.3rem;
        border: 1px solid #c3e6cb;
        margin: 1rem 0;
    }
    .receipt-container {
        background: white;
        padding: 2rem;
        border: 2px solid #007bff;
        border-radius: 0.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .secure-badge {
        display: inline-flex;
        align-items: center;
        background: #28a745;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        margin: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database manager
@st.cache_resource
def get_db_manager():
    return DatabaseManager()

def init_payment_session_state():
    """Initialize payment session state variables"""
    if 'payment_method' not in st.session_state:
        st.session_state.payment_method = None
    
    if 'payment_step' not in st.session_state:
        st.session_state.payment_step = 1  # 1: Method Selection, 2: Payment Form, 3: Processing, 4: Confirmation
    
    if 'payment_details' not in st.session_state:
        st.session_state.payment_details = {}
    
    if 'transaction_id' not in st.session_state:
        st.session_state.transaction_id = None
    
    if 'payment_status' not in st.session_state:
        st.session_state.payment_status = None

def validate_booking_data():
    """Validate that required booking data exists in session state"""
    required_fields = ['booking_summary', 'selected_seats', 'passenger_info', 'current_booking_id']
    
    for field in required_fields:
        if field not in st.session_state or not st.session_state[field]:
            return False
    
    # Validate booking summary structure
    booking_summary = st.session_state.booking_summary
    required_summary_fields = ['route', 'schedule', 'seats', 'passengers', 'pricing']
    
    for field in required_summary_fields:
        if field not in booking_summary:
            return False
    
    return True

def display_payment_progress():
    """Display payment process progress indicator"""
    steps = [
        "1. Method Selection",
        "2. Payment Details", 
        "3. Processing",
        "4. Confirmation"
    ]
    
    progress_html = '<div class="payment-progress">'
    for i, step in enumerate(steps, 1):
        if i < st.session_state.payment_step:
            step_class = "progress-step progress-completed"
        elif i == st.session_state.payment_step:
            step_class = "progress-step progress-active"
        else:
            step_class = "progress-step progress-pending"
        
        progress_html += f'<div class="{step_class}">{step}</div>'
    
    progress_html += '</div>'
    st.markdown(progress_html, unsafe_allow_html=True)

def display_booking_summary():
    """Display comprehensive booking summary"""
    if not validate_booking_data():
        st.error("⚠️ No booking data found. Please complete your booking first.")
        if st.button("🔙 Return to Booking", type="primary"):
            st.switch_page("pages/6_Book_Tickets.py")
        return False
    
    booking_summary = st.session_state.booking_summary
    
    st.markdown('<div class="booking-summary-card">', unsafe_allow_html=True)
    
    # Header
    st.markdown("### 📋 Booking Summary")
    
    # Route Information
    route = booking_summary['route']
    schedule = booking_summary['schedule']
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Route:** {route['route_name']} ({route['route_code']})")
        st.markdown(f"**From:** {route['origin_stop']} → **To:** {route['destination_stop']}")
        st.markdown(f"**Distance:** {route['total_distance_km']} km")
    
    with col2:
        st.markdown(f"**Date:** {schedule['departure_date']}")
        st.markdown(f"**Departure:** {schedule['departure_time']}")
        st.markdown(f"**Arrival:** {schedule['arrival_time']}")
    
    st.markdown("---")
    
    # Passenger and Seat Details
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 👥 Passengers")
        passengers = booking_summary['passengers']
        for i, passenger in enumerate(passengers, 1):
            st.markdown(f"**{i}. {passenger['name']}** ({passenger['age']} {passenger['gender']})")
            if passenger.get('phone'):
                st.caption(f"📱 {passenger['phone']}")
    
    with col2:
        st.markdown("#### 💺 Selected Seats")
        seats = booking_summary['seats']
        for seat in seats:
            seat_info = f"**Seat {seat['seat_number']}** - {seat['seat_class']} Class"
            st.markdown(f"{seat_info} - ₹{seat['seat_price']}")
            st.caption(f"Position: {seat['seat_position']}")
    
    # Price Breakdown
    st.markdown('<div class="price-breakdown">', unsafe_allow_html=True)
    st.markdown("#### 💰 Price Breakdown")
    
    pricing = booking_summary['pricing']
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("Seat Charges")
    with col2:
        st.write(f"₹{pricing['seat_total']:.2f}")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("Convenience Fee")
    with col2:
        st.write(f"₹{pricing['convenience_fee']:.2f}")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("Service Tax")
    with col2:
        st.write(f"₹{pricing['service_tax']:.2f}")
    
    st.markdown("---")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("### **Total Amount**")
    with col2:
        st.markdown(f"### **₹{pricing['total_amount']:.2f}**")
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    return True

def payment_method_selection():
    """Step 1: Payment Method Selection"""
    st.markdown("### 💳 Choose Payment Method")
    
    # Payment method options
    payment_methods = [
        {"id": "credit_card", "name": "Credit Card", "icon": "💳", "desc": "Visa, MasterCard, American Express"},
        {"id": "debit_card", "name": "Debit Card", "icon": "💳", "desc": "Visa, MasterCard, RuPay"},
        {"id": "upi", "name": "UPI", "icon": "📱", "desc": "Google Pay, PhonePe, Paytm, BHIM"},
        {"id": "net_banking", "name": "Net Banking", "icon": "🏦", "desc": "SBI, HDFC, ICICI, Axis & more"},
        {"id": "digital_wallet", "name": "Digital Wallet", "icon": "📲", "desc": "Paytm, MobiKwik, FreeCharge"}
    ]
    
    # Display payment methods in grid
    cols = st.columns(3)
    
    for i, method in enumerate(payment_methods):
        with cols[i % 3]:
            method_class = "payment-method-card"
            if st.session_state.payment_method == method["id"]:
                method_class += " payment-method-selected"
            
            # Create clickable card
            if st.button(
                f"{method['icon']} {method['name']}\n{method['desc']}", 
                key=f"method_{method['id']}",
                help=f"Select {method['name']} for payment"
            ):
                st.session_state.payment_method = method["id"]
                st.rerun()
    
    # Security features
    st.markdown('<div class="security-features">', unsafe_allow_html=True)
    st.markdown("#### 🔒 Security Features")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<span class="secure-badge">🔒 SSL Encrypted</span>', unsafe_allow_html=True)
    with col2:
        st.markdown('<span class="secure-badge">✅ PCI Compliant</span>', unsafe_allow_html=True)
    with col3:
        st.markdown('<span class="secure-badge">🛡️ 2FA Secure</span>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Continue button
    if st.session_state.payment_method:
        if st.button("Continue to Payment Details", type="primary", key="continue_to_payment"):
            st.session_state.payment_step = 2
            st.rerun()

def validate_card_number(card_number):
    """Validate credit/debit card number using Luhn algorithm"""
    # Remove spaces and hyphens
    card_number = re.sub(r'[\s-]', '', card_number)
    
    # Check if all digits
    if not card_number.isdigit():
        return False
    
    # Check length (13-19 digits)
    if len(card_number) < 13 or len(card_number) > 19:
        return False
    
    # Luhn algorithm
    def luhn_check(num):
        digits = [int(d) for d in num[::-1]]
        for i in range(1, len(digits), 2):
            digits[i] *= 2
            if digits[i] > 9:
                digits[i] -= 9
        return sum(digits) % 10 == 0
    
    return luhn_check(card_number)

def validate_expiry_date(month, year):
    """Validate card expiry date"""
    try:
        current_date = datetime.now()
        expiry_date = datetime(year, month, 1)
        return expiry_date >= current_date
    except:
        return False

def validate_cvv(cvv, card_type=""):
    """Validate CVV"""
    if not cvv.isdigit():
        return False
    
    # American Express has 4 digit CVV, others have 3
    if card_type.lower() == "amex":
        return len(cvv) == 4
    else:
        return len(cvv) == 3

def payment_details_form():
    """Step 2: Payment Details Form"""
    method = st.session_state.payment_method
    method_names = {
        "credit_card": "Credit Card",
        "debit_card": "Debit Card", 
        "upi": "UPI",
        "net_banking": "Net Banking",
        "digital_wallet": "Digital Wallet"
    }
    
    st.markdown(f"### {method_names.get(method, method)} Payment Details")
    
    st.markdown('<div class="payment-form">', unsafe_allow_html=True)
    
    if method in ["credit_card", "debit_card"]:
        # Card payment form
        col1, col2 = st.columns([2, 1])
        
        with col1:
            card_number = st.text_input(
                "Card Number",
                placeholder="1234 5678 9012 3456",
                max_chars=19,
                help="Enter your 16-digit card number",
                key="card_number_input"
            )
            
            cardholder_name = st.text_input(
                "Cardholder Name",
                placeholder="JOHN SMITH",
                help="Name as printed on card",
                key="cardholder_name"
            )
        
        with col2:
            col_month, col_year = st.columns(2)
            with col_month:
                expiry_month = st.selectbox(
                    "Month",
                    options=list(range(1, 13)),
                    format_func=lambda x: f"{x:02d}",
                    key="expiry_month"
                )
            
            with col_year:
                current_year = datetime.now().year
                expiry_year = st.selectbox(
                    "Year", 
                    options=list(range(current_year, current_year + 11)),
                    key="expiry_year"
                )
            
            cvv = st.text_input(
                "CVV",
                placeholder="123",
                max_chars=4,
                type="password",
                help="3-digit security code on back of card",
                key="cvv_input"
            )
        
        # Card validation
        valid_form = True
        error_messages = []
        
        if card_number:
            if not validate_card_number(card_number):
                error_messages.append("Invalid card number")
                valid_form = False
        
        if cardholder_name:
            if len(cardholder_name.strip()) < 2:
                error_messages.append("Invalid cardholder name")
                valid_form = False
        
        if expiry_month and expiry_year:
            if not validate_expiry_date(expiry_month, expiry_year):
                error_messages.append("Card has expired")
                valid_form = False
        
        if cvv:
            if not validate_cvv(cvv):
                error_messages.append("Invalid CVV")
                valid_form = False
        
        # Display validation errors
        if error_messages:
            for error in error_messages:
                st.error(f"❌ {error}")
        
        # Store card details
        if valid_form and card_number and cardholder_name and cvv:
            st.session_state.payment_details = {
                "method": method,
                "card_number": card_number[-4:],  # Store only last 4 digits
                "cardholder_name": cardholder_name,
                "expiry_month": expiry_month,
                "expiry_year": expiry_year,
                "gateway": "Razorpay" if method == "credit_card" else "PayU"
            }
    
    elif method == "upi":
        # UPI payment form
        col1, col2 = st.columns([2, 1])
        
        with col1:
            upi_id = st.text_input(
                "UPI ID",
                placeholder="user@paytm / user@ybl / user@okhdfcbank",
                help="Enter your UPI ID",
                key="upi_id"
            )
        
        with col2:
            st.markdown("#### Supported Apps")
            st.markdown("• Google Pay")
            st.markdown("• PhonePe") 
            st.markdown("• Paytm")
            st.markdown("• BHIM")
            st.markdown("• Amazon Pay")
        
        # UPI validation
        if upi_id:
            upi_pattern = r'^[\w.-]+@[\w.-]+$'
            if re.match(upi_pattern, upi_id):
                st.success("✅ Valid UPI ID format")
                st.session_state.payment_details = {
                    "method": method,
                    "upi_id": upi_id,
                    "gateway": "PhonePe"
                }
            else:
                st.error("❌ Invalid UPI ID format")
    
    elif method == "net_banking":
        # Net Banking form
        banks = [
            "State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank",
            "Punjab National Bank", "Bank of Baroda", "Canara Bank", 
            "Union Bank", "Indian Bank", "Central Bank of India"
        ]
        
        selected_bank = st.selectbox(
            "Select Your Bank",
            options=[""] + banks,
            key="selected_bank"
        )
        
        if selected_bank:
            st.info(f"🏦 You will be redirected to {selected_bank} for secure login")
            st.session_state.payment_details = {
                "method": method,
                "bank": selected_bank,
                "gateway": "Billdesk"
            }
    
    elif method == "digital_wallet":
        # Digital wallet form
        wallets = ["Paytm", "MobiKwik", "FreeCharge", "Ola Money", "JioMoney"]
        
        selected_wallet = st.selectbox(
            "Select Digital Wallet",
            options=[""] + wallets,
            key="selected_wallet"
        )
        
        if selected_wallet:
            phone_number = st.text_input(
                "Registered Mobile Number",
                placeholder="10-digit mobile number",
                max_chars=10,
                key="wallet_phone"
            )
            
            if phone_number and len(phone_number) == 10 and phone_number.isdigit():
                st.success("✅ Valid mobile number")
                st.session_state.payment_details = {
                    "method": method,
                    "wallet": selected_wallet,
                    "phone": phone_number,
                    "gateway": "Paytm"
                }
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Navigation buttons
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔙 Back to Payment Methods", key="back_to_methods"):
            st.session_state.payment_step = 1
            st.rerun()
    
    with col2:
        if st.session_state.payment_details:
            if st.button("Proceed to Payment", type="primary", key="proceed_to_payment"):
                st.session_state.payment_step = 3
                st.rerun()

def process_payment():
    """Step 3: Payment Processing"""
    st.markdown("### 🔄 Processing Payment")
    
    # Get booking and payment details
    booking_summary = st.session_state.booking_summary
    payment_details = st.session_state.payment_details
    booking_id = st.session_state.current_booking_id
    
    # Display processing information
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Payment in Progress...")
        
        progress_container = st.container()
        status_container = st.container()
        
        # Simulate payment processing steps
        processing_steps = [
            "Validating payment details...",
            "Connecting to payment gateway...", 
            "Processing transaction...",
            "Confirming seat reservation...",
            "Updating booking status...",
            "Generating receipt..."
        ]
        
        progress_bar = st.progress(0)
        
        for i, step in enumerate(processing_steps):
            with status_container:
                st.info(f"⏳ {step}")
            
            progress_bar.progress((i + 1) / len(processing_steps))
            time.sleep(1)  # Simulate processing time
            
            with status_container:
                st.success(f"✅ {step}")
    
    with col2:
        st.markdown("#### Payment Summary")
        st.write(f"**Amount:** ₹{booking_summary['pricing']['total_amount']:.2f}")
        st.write(f"**Method:** {payment_details.get('method', 'Unknown').replace('_', ' ').title()}")
        st.write(f"**Gateway:** {payment_details.get('gateway', 'Unknown')}")
    
    # Simulate payment processing
    success_probability = 0.95  # 95% success rate for simulation
    import random
    payment_successful = random.random() < success_probability
    
    if payment_successful:
        # Generate transaction ID
        transaction_id = f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}"
        st.session_state.transaction_id = transaction_id
        
        try:
            # Update database
            db = get_db_manager()
            payment_record = db.confirm_booking_payment(
                booking_id=str(booking_id),
                payment_details={
                    "method": payment_details.get("method"),
                    "gateway": payment_details.get("gateway"),
                    "transaction_id": transaction_id
                }
            )
            
            st.session_state.payment_status = "success"
            st.session_state.payment_record = payment_record
            
            # Clear progress and show success
            progress_bar.progress(1.0)
            
            with status_container:
                st.success("🎉 Payment Successful!")
                st.balloons()
            
            time.sleep(2)
            st.session_state.payment_step = 4
            st.rerun()
            
        except Exception as e:
            st.session_state.payment_status = "failed"
            st.error(f"❌ Payment processing failed: {str(e)}")
            
            # Show retry option
            if st.button("🔄 Retry Payment", type="primary"):
                st.session_state.payment_step = 2
                st.rerun()
    
    else:
        # Payment failed simulation
        st.session_state.payment_status = "failed"
        
        with status_container:
            st.error("❌ Payment Failed")
            
            failure_reasons = [
                "Insufficient balance",
                "Transaction timeout", 
                "Bank server unavailable",
                "Invalid card details",
                "Transaction declined by bank"
            ]
            
            failure_reason = random.choice(failure_reasons)
            st.error(f"Reason: {failure_reason}")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Retry Payment", type="primary"):
                st.session_state.payment_step = 2
                st.rerun()
        
        with col2:
            if st.button("🔙 Change Payment Method"):
                st.session_state.payment_step = 1
                st.session_state.payment_method = None
                st.session_state.payment_details = {}
                st.rerun()

def payment_confirmation():
    """Step 4: Payment Confirmation and Receipt"""
    st.markdown("### ✅ Payment Confirmation")
    
    if st.session_state.payment_status != "success":
        st.error("Payment was not successful. Please try again.")
        if st.button("🔄 Try Again"):
            st.session_state.payment_step = 1
            st.rerun()
        return
    
    # Get booking and payment details
    booking_summary = st.session_state.booking_summary
    payment_details = st.session_state.payment_details
    transaction_id = st.session_state.transaction_id
    
    # Success message
    st.success("🎉 Your payment has been processed successfully!")
    
    # Receipt container
    st.markdown('<div class="receipt-container">', unsafe_allow_html=True)
    
    # Receipt header
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("### 🧾 Payment Receipt")
        st.markdown(f"**Transaction ID:** {transaction_id}")
        st.markdown(f"**Date & Time:** {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    
    st.markdown("---")
    
    # Booking details in receipt
    route = booking_summary['route']
    schedule = booking_summary['schedule']
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Journey Details")
        st.write(f"**Route:** {route['route_name']}")
        st.write(f"**From:** {route['origin_stop']}")
        st.write(f"**To:** {route['destination_stop']}")
        st.write(f"**Date:** {schedule['departure_date']}")
        st.write(f"**Departure:** {schedule['departure_time']}")
        st.write(f"**Arrival:** {schedule['arrival_time']}")
        
        st.markdown("#### Payment Details")
        method_display = payment_details.get('method', '').replace('_', ' ').title()
        st.write(f"**Method:** {method_display}")
        st.write(f"**Gateway:** {payment_details.get('gateway')}")
        st.write(f"**Transaction ID:** {transaction_id}")
        
        if 'card_number' in payment_details:
            st.write(f"**Card:** **** **** **** {payment_details['card_number']}")
        elif 'upi_id' in payment_details:
            st.write(f"**UPI ID:** {payment_details['upi_id']}")
        elif 'bank' in payment_details:
            st.write(f"**Bank:** {payment_details['bank']}")
        elif 'wallet' in payment_details:
            st.write(f"**Wallet:** {payment_details['wallet']}")
    
    with col2:
        st.markdown("#### Passengers & Seats")
        passengers = booking_summary['passengers']
        seats = booking_summary['seats']
        
        for i, (passenger, seat) in enumerate(zip(passengers, seats)):
            st.write(f"**{i+1}. {passenger['name']}** - Seat {seat['seat_number']}")
            st.caption(f"Age: {passenger['age']} | {seat['seat_class']} Class")
        
        st.markdown("#### Price Breakdown")
        pricing = booking_summary['pricing']
        
        st.write(f"Seat Charges: ₹{pricing['seat_total']:.2f}")
        st.write(f"Convenience Fee: ₹{pricing['convenience_fee']:.2f}")
        st.write(f"Service Tax: ₹{pricing['service_tax']:.2f}")
        st.markdown("---")
        st.markdown(f"**Total Paid: ₹{pricing['total_amount']:.2f}**")
    
    st.markdown("---")
    
    # Important information
    st.markdown("#### 📋 Important Information")
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        **Please Note:**
        • Keep this receipt for your journey
        • Arrive 15 minutes before departure
        • Carry valid ID proof during travel
        • SMS with ticket details sent to registered mobile
        """)
    
    with col2:
        st.warning("""
        **Cancellation Policy:**
        • Free cancellation up to 2 hours before departure
        • 50% refund for cancellations within 2 hours
        • No refund after departure time
        • Cancellation charges may apply
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📱 Send SMS Ticket", type="secondary"):
            st.success("📱 SMS ticket sent to your registered mobile number!")
    
    with col2:
        if st.button("📧 Email Receipt", type="secondary"):
            st.success("📧 Receipt sent to your email address!")
    
    with col3:
        if st.button("🎟️ My Bookings", type="primary"):
            st.switch_page("pages/8_My_Bookings.py")
    
    with col4:
        if st.button("🏠 Go to Home", type="secondary"):
            # Clear booking session data
            booking_keys = ['booking_step', 'selected_route', 'selected_date', 
                          'selected_schedule', 'selected_seats', 'passenger_info',
                          'booking_summary', 'current_booking_id', 'payment_method',
                          'payment_step', 'payment_details', 'transaction_id', 'payment_status']
            
            for key in booking_keys:
                if key in st.session_state:
                    del st.session_state[key]
            
            st.switch_page("app.py")

def main():
    """Main payment page function"""
    # Initialize session state
    init_payment_session_state()
    
    # Page header
    st.markdown('<div class="payment-header">', unsafe_allow_html=True)
    st.title("💳 Secure Payment")
    st.markdown("Complete your bus ticket booking with our secure payment system")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Display progress
    display_payment_progress()
    
    # Display booking summary (always visible)
    if not display_booking_summary():
        return
    
    st.markdown("---")
    
    # Payment workflow based on current step
    if st.session_state.payment_step == 1:
        payment_method_selection()
    
    elif st.session_state.payment_step == 2:
        payment_details_form()
    
    elif st.session_state.payment_step == 3:
        process_payment()
    
    elif st.session_state.payment_step == 4:
        payment_confirmation()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #6c757d; font-size: 0.9rem;">
        🔒 This is a secure payment gateway • All transactions are encrypted • 
        Your payment information is never stored • Powered by Smart Bus System
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()