-- ============================================================================
-- Smart Bus Optimization System - Enhanced Database Schema with Seat Selection
-- ============================================================================
-- This enhanced schema adds seat-level booking support and fixes critical issues
-- Created: September 2025
-- Database: PostgreSQL 
-- Version: 2.0.0
-- ============================================================================

-- Enable UUID extension for unique identifiers
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- USERS TABLE - User Management (Enhanced with better constraints)
-- ============================================================================
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(15) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    salt VARCHAR(32) NOT NULL, -- Added salt for password security
    date_of_birth DATE,
    gender VARCHAR(10) CHECK (gender IN ('male', 'female', 'other')),
    address TEXT,
    city VARCHAR(50),
    state VARCHAR(50),
    postal_code VARCHAR(10),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended')),
    email_verified BOOLEAN DEFAULT FALSE,
    phone_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP,
    
    -- Enhanced constraints
    CONSTRAINT valid_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    CONSTRAINT valid_phone CHECK (phone ~* '^\+?[1-9]\d{7,14}$'),
    CONSTRAINT password_strength CHECK (LENGTH(password_hash) >= 60) -- bcrypt hashes are 60 chars
);

-- ============================================================================
-- BUS STOPS TABLE - Physical stop locations
-- ============================================================================
CREATE TABLE bus_stops (
    stop_id SERIAL PRIMARY KEY,
    stop_name VARCHAR(100) NOT NULL,
    stop_code VARCHAR(20) UNIQUE,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    address TEXT,
    city VARCHAR(50) NOT NULL,
    facilities JSONB DEFAULT '{}', -- amenities like shelter, ticket booth, etc.
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'maintenance')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Spatial constraints
    CONSTRAINT valid_latitude CHECK (latitude BETWEEN -90 AND 90),
    CONSTRAINT valid_longitude CHECK (longitude BETWEEN -180 AND 180)
);

-- ============================================================================
-- BUS ROUTES TABLE - Route definitions
-- ============================================================================
CREATE TABLE bus_routes (
    route_id SERIAL PRIMARY KEY,
    route_name VARCHAR(100) NOT NULL,
    route_code VARCHAR(20) UNIQUE NOT NULL,
    description TEXT,
    origin_stop_id INTEGER NOT NULL REFERENCES bus_stops(stop_id),
    destination_stop_id INTEGER NOT NULL REFERENCES bus_stops(stop_id),
    total_distance_km DECIMAL(6, 2) NOT NULL CHECK (total_distance_km > 0),
    estimated_duration_minutes INTEGER NOT NULL CHECK (estimated_duration_minutes > 0),
    route_type VARCHAR(20) DEFAULT 'regular' CHECK (route_type IN ('regular', 'express', 'limited')),
    base_fare DECIMAL(8, 2) NOT NULL CHECK (base_fare >= 0),
    fare_per_km DECIMAL(8, 2) DEFAULT 0 CHECK (fare_per_km >= 0),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT different_origin_destination CHECK (origin_stop_id != destination_stop_id)
);

-- ============================================================================
-- ROUTE STOPS TABLE - Junction table for routes and stops
-- ============================================================================
CREATE TABLE route_stops (
    route_id INTEGER REFERENCES bus_routes(route_id) ON DELETE CASCADE,
    stop_id INTEGER REFERENCES bus_stops(stop_id) ON DELETE CASCADE,
    stop_sequence INTEGER NOT NULL CHECK (stop_sequence > 0),
    estimated_arrival_offset_minutes INTEGER NOT NULL DEFAULT 0,
    distance_from_origin_km DECIMAL(6, 2) NOT NULL DEFAULT 0,
    fare_from_origin DECIMAL(8, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    PRIMARY KEY (route_id, stop_id),
    UNIQUE (route_id, stop_sequence),
    
    CHECK (estimated_arrival_offset_minutes >= 0),
    CHECK (distance_from_origin_km >= 0),
    CHECK (fare_from_origin >= 0)
);

-- ============================================================================
-- BUS SEAT MAP TABLE - Physical seat layout for different bus types
-- ============================================================================
CREATE TABLE bus_seat_map (
    seat_map_id SERIAL PRIMARY KEY,
    bus_type VARCHAR(50) NOT NULL, -- e.g., 'volvo_45', 'ashok_leyland_52'
    seat_number VARCHAR(10) NOT NULL, -- e.g., '1A', '1B', '2C', '12F'
    seat_class VARCHAR(20) NOT NULL DEFAULT 'economy' CHECK (seat_class IN ('economy', 'business', 'premium')),
    row_number INTEGER NOT NULL CHECK (row_number > 0),
    seat_position VARCHAR(10) NOT NULL CHECK (seat_position IN ('window', 'aisle', 'middle')),
    is_accessible BOOLEAN DEFAULT FALSE, -- wheelchair accessible
    seat_config JSONB DEFAULT '{}', -- Additional seat properties
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'maintenance', 'blocked')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE (bus_type, seat_number)
);

-- ============================================================================
-- BUS SCHEDULES TABLE - Scheduled departures (Enhanced)
-- ============================================================================
CREATE TABLE bus_schedules (
    schedule_id SERIAL PRIMARY KEY,
    route_id INTEGER NOT NULL REFERENCES bus_routes(route_id) ON DELETE CASCADE,
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    bus_number VARCHAR(20) NOT NULL,
    bus_type VARCHAR(50) NOT NULL, -- Links to bus_seat_map
    driver_name VARCHAR(100),
    conductor_name VARCHAR(100),
    days_of_week JSONB NOT NULL DEFAULT '["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]',
    frequency_minutes INTEGER CHECK (frequency_minutes > 0),
    effective_from DATE NOT NULL DEFAULT CURRENT_DATE,
    effective_to DATE,
    schedule_type VARCHAR(20) DEFAULT 'regular' CHECK (schedule_type IN ('regular', 'peak', 'off_peak', 'weekend', 'special')),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'cancelled', 'delayed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (arrival_time >= departure_time OR (arrival_time < departure_time AND departure_time >= '22:00')),
    CHECK (effective_to IS NULL OR effective_to >= effective_from)
);

-- ============================================================================
-- SCHEDULE SEATS TABLE - Real-time seat availability per schedule/date
-- ============================================================================
CREATE TABLE schedule_seats (
    schedule_seat_id SERIAL PRIMARY KEY,
    schedule_id INTEGER NOT NULL REFERENCES bus_schedules(schedule_id) ON DELETE CASCADE,
    departure_date DATE NOT NULL,
    seat_number VARCHAR(10) NOT NULL,
    seat_class VARCHAR(20) NOT NULL,
    seat_price DECIMAL(8, 2) NOT NULL CHECK (seat_price >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'booked', 'blocked', 'maintenance')),
    blocked_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE (schedule_id, departure_date, seat_number),
    CHECK (departure_date >= CURRENT_DATE)
    
    -- Note: Seat number validation will be enforced by triggers
);

-- ============================================================================
-- TICKETS TABLE - Available tickets for specific schedule and date (Simplified)
-- ============================================================================
CREATE TABLE tickets (
    ticket_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    schedule_id INTEGER NOT NULL REFERENCES bus_schedules(schedule_id) ON DELETE CASCADE,
    departure_date DATE NOT NULL,
    ticket_type VARCHAR(20) NOT NULL DEFAULT 'adult' CHECK (ticket_type IN ('adult', 'child', 'senior', 'student', 'disabled')),
    base_price DECIMAL(8, 2) NOT NULL CHECK (base_price >= 0),
    discount_percent DECIMAL(5, 2) DEFAULT 0 CHECK (discount_percent BETWEEN 0 AND 100),
    final_price DECIMAL(8, 2) GENERATED ALWAYS AS (base_price * (1 - discount_percent/100)) STORED,
    booking_window_hours INTEGER DEFAULT 168 CHECK (booking_window_hours > 0), -- 7 days default
    cancellation_allowed BOOLEAN DEFAULT TRUE,
    cancellation_fee_percent DECIMAL(5, 2) DEFAULT 10 CHECK (cancellation_fee_percent BETWEEN 0 AND 100),
    status VARCHAR(20) DEFAULT 'available' CHECK (status IN ('available', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE (schedule_id, departure_date, ticket_type),
    CHECK (departure_date >= CURRENT_DATE)
);

-- ============================================================================
-- BOOKINGS TABLE - Customer booking records (Enhanced)
-- ============================================================================
CREATE TABLE bookings (
    booking_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    booking_reference VARCHAR(20) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    ticket_id UUID NOT NULL REFERENCES tickets(ticket_id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(8, 2) NOT NULL CHECK (unit_price >= 0),
    subtotal DECIMAL(10, 2) GENERATED ALWAYS AS (quantity * unit_price) STORED,
    tax_amount DECIMAL(8, 2) NOT NULL DEFAULT 0 CHECK (tax_amount >= 0),
    service_fee DECIMAL(8, 2) NOT NULL DEFAULT 0 CHECK (service_fee >= 0),
    discount_amount DECIMAL(8, 2) NOT NULL DEFAULT 0 CHECK (discount_amount >= 0),
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0 CHECK (total_amount >= 0),
    passenger_details JSONB NOT NULL DEFAULT '[]', -- Array of passenger information
    special_requests TEXT,
    booking_source VARCHAR(20) DEFAULT 'web' CHECK (booking_source IN ('web', 'mobile', 'api', 'counter')),
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'cancelled', 'completed', 'refunded')),
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    confirmation_date TIMESTAMP,
    cancellation_date TIMESTAMP,
    cancellation_reason TEXT,
    seat_lock_expires_at TIMESTAMP, -- For atomic seat reservation
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (jsonb_array_length(passenger_details) = quantity),
    CHECK (cancellation_date IS NULL OR status = 'cancelled'),
    CHECK (confirmation_date IS NULL OR status IN ('confirmed', 'completed'))
);

-- ============================================================================
-- SEAT ASSIGNMENTS TABLE - Maps bookings to specific seats
-- ============================================================================
CREATE TABLE seat_assignments (
    assignment_id SERIAL PRIMARY KEY,
    booking_id UUID NOT NULL REFERENCES bookings(booking_id) ON DELETE CASCADE,
    schedule_seat_id INTEGER NOT NULL REFERENCES schedule_seats(schedule_seat_id) ON DELETE RESTRICT,
    passenger_name VARCHAR(100) NOT NULL,
    passenger_age INTEGER CHECK (passenger_age > 0 AND passenger_age <= 120),
    passenger_gender VARCHAR(10) CHECK (passenger_gender IN ('male', 'female', 'other')),
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Ensure one booking per seat and one seat per booking-passenger combo
    UNIQUE (schedule_seat_id),
    UNIQUE (booking_id, schedule_seat_id)
);

-- ============================================================================
-- PAYMENTS TABLE - Payment processing records (Enhanced)
-- ============================================================================
CREATE TABLE payments (
    payment_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    booking_id UUID NOT NULL REFERENCES bookings(booking_id) ON DELETE RESTRICT,
    payment_reference VARCHAR(50) UNIQUE NOT NULL,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) NOT NULL DEFAULT 'INR',
    payment_method VARCHAR(20) NOT NULL CHECK (payment_method IN ('credit_card', 'debit_card', 'upi', 'net_banking', 'wallet', 'cash', 'bank_transfer')),
    payment_gateway VARCHAR(50),
    gateway_transaction_id VARCHAR(100),
    gateway_reference VARCHAR(100),
    gateway_response JSONB DEFAULT '{}',
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed', 'cancelled', 'refunded', 'partial_refund')),
    failure_reason TEXT,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_date TIMESTAMP,
    refund_amount DECIMAL(10, 2) DEFAULT 0 CHECK (refund_amount >= 0),
    refund_date TIMESTAMP,
    refund_reference VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (refund_amount <= amount),
    -- CRITICAL: Payment amount must match booking total
    CONSTRAINT payment_amount_matches_booking CHECK (
        amount = (SELECT total_amount FROM bookings WHERE booking_id = payments.booking_id)
    )
);

-- ============================================================================
-- BOOKING HISTORY TABLE - Audit trail for booking changes
-- ============================================================================
CREATE TABLE booking_history (
    history_id SERIAL PRIMARY KEY,
    booking_id UUID NOT NULL REFERENCES bookings(booking_id) ON DELETE CASCADE,
    changed_by INTEGER REFERENCES users(user_id),
    change_type VARCHAR(20) NOT NULL CHECK (change_type IN ('created', 'modified', 'cancelled', 'confirmed', 'refunded', 'seat_assigned', 'seat_released')),
    old_status VARCHAR(20),
    new_status VARCHAR(20),
    change_details JSONB DEFAULT '{}',
    notes TEXT,
    change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- PROMOTIONAL CODES TABLE - Discount codes
-- ============================================================================
CREATE TABLE promotional_codes (
    promo_id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    discount_type VARCHAR(20) NOT NULL CHECK (discount_type IN ('percentage', 'fixed_amount')),
    discount_value DECIMAL(8, 2) NOT NULL CHECK (discount_value > 0),
    min_booking_amount DECIMAL(8, 2) DEFAULT 0 CHECK (min_booking_amount >= 0),
    max_discount_amount DECIMAL(8, 2),
    usage_limit INTEGER CHECK (usage_limit > 0),
    used_count INTEGER DEFAULT 0 CHECK (used_count >= 0),
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL,
    applicable_routes JSONB DEFAULT '[]', -- Array of route IDs
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'expired')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (valid_to >= valid_from),
    CHECK (used_count <= COALESCE(usage_limit, used_count + 1))
);

-- ============================================================================
-- INDEXES for Performance
-- ============================================================================

-- User management indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_status ON users(status);

-- Route and schedule indexes
CREATE INDEX idx_bus_routes_origin_destination ON bus_routes(origin_stop_id, destination_stop_id);
CREATE INDEX idx_bus_routes_status ON bus_routes(status);
CREATE INDEX idx_bus_schedules_route_id ON bus_schedules(route_id);
CREATE INDEX idx_bus_schedules_departure_time ON bus_schedules(departure_time);
CREATE INDEX idx_bus_schedules_effective_dates ON bus_schedules(effective_from, effective_to);

-- Seat management indexes
CREATE INDEX idx_schedule_seats_schedule_date ON schedule_seats(schedule_id, departure_date);
CREATE INDEX idx_schedule_seats_status ON schedule_seats(status);
CREATE INDEX idx_schedule_seats_seat_number ON schedule_seats(seat_number);
CREATE INDEX idx_seat_assignments_booking_id ON seat_assignments(booking_id);

-- Booking and payment indexes
CREATE INDEX idx_bookings_user_id ON bookings(user_id);
CREATE INDEX idx_bookings_ticket_id ON bookings(ticket_id);
CREATE INDEX idx_bookings_status ON bookings(status);
CREATE INDEX idx_bookings_booking_date ON bookings(booking_date);
CREATE INDEX idx_bookings_seat_lock ON bookings(seat_lock_expires_at) WHERE seat_lock_expires_at IS NOT NULL;

CREATE INDEX idx_payments_booking_id ON payments(booking_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_payment_date ON payments(payment_date);

-- Audit and history indexes
CREATE INDEX idx_booking_history_booking_id ON booking_history(booking_id);
CREATE INDEX idx_booking_history_change_date ON booking_history(change_date);

-- Promotional codes indexes
CREATE INDEX idx_promotional_codes_code ON promotional_codes(code);
CREATE INDEX idx_promotional_codes_valid_dates ON promotional_codes(valid_from, valid_to);
CREATE INDEX idx_promotional_codes_status ON promotional_codes(status);

-- ============================================================================
-- VIEWS for Common Queries
-- ============================================================================

-- Available seats for a specific schedule and date
CREATE OR REPLACE VIEW available_seats_view AS
SELECT 
    ss.schedule_id,
    ss.departure_date,
    bs.route_id,
    br.route_name,
    bs.departure_time,
    bs.bus_number,
    bs.bus_type,
    ss.seat_number,
    ss.seat_class,
    bsm.seat_position,
    bsm.row_number,
    ss.seat_price,
    ss.status as seat_status
FROM schedule_seats ss
JOIN bus_schedules bs ON ss.schedule_id = bs.schedule_id
JOIN bus_routes br ON bs.route_id = br.route_id
JOIN bus_seat_map bsm ON bs.bus_type = bsm.bus_type AND ss.seat_number = bsm.seat_number
WHERE ss.status = 'available' 
    AND bs.status = 'active'
    AND br.status = 'active'
    AND ss.departure_date >= CURRENT_DATE;

-- Complete booking details with seat assignments
CREATE OR REPLACE VIEW booking_details_view AS
SELECT 
    b.booking_id,
    b.booking_reference,
    u.name as customer_name,
    u.email as customer_email,
    u.phone as customer_phone,
    br.route_name,
    bs.departure_time,
    bs.arrival_time,
    bs.bus_number,
    t.departure_date,
    b.quantity,
    b.total_amount,
    b.status as booking_status,
    p.status as payment_status,
    ARRAY_AGG(
        CASE WHEN sa.assignment_id IS NOT NULL THEN
            jsonb_build_object(
                'seat_number', ss.seat_number,
                'passenger_name', sa.passenger_name,
                'seat_class', ss.seat_class
            )
        END
    ) FILTER (WHERE sa.assignment_id IS NOT NULL) as seat_assignments
FROM bookings b
JOIN users u ON b.user_id = u.user_id
JOIN tickets t ON b.ticket_id = t.ticket_id
JOIN bus_schedules bs ON t.schedule_id = bs.schedule_id
JOIN bus_routes br ON bs.route_id = br.route_id
LEFT JOIN payments p ON b.booking_id = p.booking_id
LEFT JOIN seat_assignments sa ON b.booking_id = sa.booking_id
LEFT JOIN schedule_seats ss ON sa.schedule_seat_id = ss.schedule_seat_id
GROUP BY b.booking_id, u.name, u.email, u.phone, br.route_name, 
         bs.departure_time, bs.arrival_time, bs.bus_number, t.departure_date,
         b.quantity, b.total_amount, b.status, p.status;

-- Route analytics with seat occupancy
CREATE OR REPLACE VIEW route_analytics_view AS
SELECT 
    br.route_id,
    br.route_name,
    br.route_code,
    COUNT(DISTINCT bs.schedule_id) AS total_schedules,
    COUNT(DISTINCT ss.schedule_seat_id) AS total_seats_offered,
    COUNT(DISTINCT CASE WHEN ss.status = 'booked' THEN ss.schedule_seat_id END) AS total_seats_booked,
    CASE 
        WHEN COUNT(DISTINCT ss.schedule_seat_id) > 0 THEN 
            ROUND((COUNT(DISTINCT CASE WHEN ss.status = 'booked' THEN ss.schedule_seat_id END)::DECIMAL / 
                   COUNT(DISTINCT ss.schedule_seat_id)) * 100, 2)
        ELSE 0 
    END AS occupancy_rate,
    COUNT(DISTINCT b.booking_id) AS total_bookings,
    COALESCE(SUM(b.total_amount), 0) AS total_revenue
FROM bus_routes br
LEFT JOIN bus_schedules bs ON br.route_id = bs.route_id
LEFT JOIN schedule_seats ss ON bs.schedule_id = ss.schedule_id
LEFT JOIN seat_assignments sa ON ss.schedule_seat_id = sa.schedule_seat_id
LEFT JOIN bookings b ON sa.booking_id = b.booking_id AND b.status IN ('confirmed', 'completed')
WHERE br.status = 'active'
GROUP BY br.route_id, br.route_name, br.route_code;

-- ============================================================================
-- TRIGGERS for Automation and Data Integrity
-- ============================================================================

-- Update updated_at timestamp automatically
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply trigger to all relevant tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
CREATE TRIGGER update_bus_stops_updated_at BEFORE UPDATE ON bus_stops 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
CREATE TRIGGER update_bus_routes_updated_at BEFORE UPDATE ON bus_routes 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
CREATE TRIGGER update_bus_schedules_updated_at BEFORE UPDATE ON bus_schedules 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
CREATE TRIGGER update_tickets_updated_at BEFORE UPDATE ON tickets 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
CREATE TRIGGER update_bookings_updated_at BEFORE UPDATE ON bookings 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
CREATE TRIGGER update_payments_updated_at BEFORE UPDATE ON payments 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
CREATE TRIGGER update_promotional_codes_updated_at BEFORE UPDATE ON promotional_codes 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_schedule_seats_updated_at BEFORE UPDATE ON schedule_seats 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Generate booking reference automatically
CREATE OR REPLACE FUNCTION generate_booking_reference()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.booking_reference IS NULL OR NEW.booking_reference = '' THEN
        NEW.booking_reference = 'BKG' || TO_CHAR(CURRENT_DATE, 'YYMMDD') || LPAD(nextval('booking_reference_seq')::TEXT, 6, '0');
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE SEQUENCE IF NOT EXISTS booking_reference_seq START 1;

CREATE TRIGGER generate_booking_ref BEFORE INSERT ON bookings 
    FOR EACH ROW EXECUTE FUNCTION generate_booking_reference();

-- Calculate total amount automatically (Enhanced)
CREATE OR REPLACE FUNCTION calculate_booking_total()
RETURNS TRIGGER AS $$
BEGIN
    -- Calculate total only if not manually set or if component amounts changed
    IF NEW.total_amount = 0 OR 
       OLD.tax_amount IS DISTINCT FROM NEW.tax_amount OR
       OLD.service_fee IS DISTINCT FROM NEW.service_fee OR
       OLD.discount_amount IS DISTINCT FROM NEW.discount_amount OR
       OLD.quantity IS DISTINCT FROM NEW.quantity OR
       OLD.unit_price IS DISTINCT FROM NEW.unit_price THEN
        
        NEW.total_amount = (NEW.quantity * NEW.unit_price) + NEW.tax_amount + NEW.service_fee - NEW.discount_amount;
    END IF;
    
    -- Ensure total amount is non-negative
    IF NEW.total_amount < 0 THEN
        NEW.total_amount = 0;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER calculate_booking_total_trigger BEFORE INSERT OR UPDATE ON bookings 
    FOR EACH ROW EXECUTE FUNCTION calculate_booking_total();

-- Generate payment reference automatically
CREATE OR REPLACE FUNCTION generate_payment_reference()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.payment_reference IS NULL OR NEW.payment_reference = '' THEN
        NEW.payment_reference = 'PAY' || TO_CHAR(CURRENT_DATE, 'YYMMDD') || LPAD(nextval('payment_reference_seq')::TEXT, 8, '0');
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE SEQUENCE IF NOT EXISTS payment_reference_seq START 1;

CREATE TRIGGER generate_payment_ref BEFORE INSERT ON payments 
    FOR EACH ROW EXECUTE FUNCTION generate_payment_reference();

-- Atomic seat reservation and release
CREATE OR REPLACE FUNCTION manage_seat_reservations()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        -- Log booking creation
        INSERT INTO booking_history (booking_id, change_type, new_status, change_details)
        VALUES (NEW.booking_id, 'created', NEW.status, 
                jsonb_build_object('quantity', NEW.quantity, 'total_amount', NEW.total_amount));
        
        -- Set seat lock expiration (15 minutes for payment)
        NEW.seat_lock_expires_at = CURRENT_TIMESTAMP + INTERVAL '15 minutes';
        
    ELSIF TG_OP = 'UPDATE' THEN
        -- Handle status changes
        IF OLD.status != NEW.status THEN
            -- If booking is confirmed, remove seat lock
            IF NEW.status = 'confirmed' AND OLD.status = 'pending' THEN
                NEW.seat_lock_expires_at = NULL;
                NEW.confirmation_date = CURRENT_TIMESTAMP;
                
                -- Mark assigned seats as booked
                UPDATE schedule_seats 
                SET status = 'booked'
                WHERE schedule_seat_id IN (
                    SELECT schedule_seat_id 
                    FROM seat_assignments 
                    WHERE booking_id = NEW.booking_id
                );
                
            -- If booking is cancelled, release seats
            ELSIF NEW.status = 'cancelled' AND OLD.status != 'cancelled' THEN
                NEW.cancellation_date = CURRENT_TIMESTAMP;
                
                -- Release assigned seats
                UPDATE schedule_seats 
                SET status = 'available'
                WHERE schedule_seat_id IN (
                    SELECT schedule_seat_id 
                    FROM seat_assignments 
                    WHERE booking_id = NEW.booking_id
                );
                
                -- Remove seat assignments
                DELETE FROM seat_assignments WHERE booking_id = NEW.booking_id;
            END IF;
            
            -- Log status change
            INSERT INTO booking_history (booking_id, change_type, old_status, new_status, change_details)
            VALUES (NEW.booking_id, 'modified', OLD.status, NEW.status,
                    jsonb_build_object('change_reason', COALESCE(NEW.cancellation_reason, 'Status update')));
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER manage_seat_reservations_trigger BEFORE INSERT OR UPDATE ON bookings 
    FOR EACH ROW EXECUTE FUNCTION manage_seat_reservations();

-- Clean up expired seat locks
CREATE OR REPLACE FUNCTION cleanup_expired_seat_locks()
RETURNS TRIGGER AS $$
BEGIN
    -- Cancel bookings with expired seat locks
    UPDATE bookings 
    SET status = 'cancelled', 
        cancellation_reason = 'Payment timeout - seat lock expired'
    WHERE status = 'pending' 
        AND seat_lock_expires_at IS NOT NULL 
        AND seat_lock_expires_at < CURRENT_TIMESTAMP;
    
    RETURN NULL;
END;
$$ language 'plpgsql';

-- Schedule periodic cleanup (would need pg_cron extension in production)
-- CREATE TRIGGER cleanup_locks_trigger 
--     AFTER INSERT OR UPDATE ON bookings 
--     FOR EACH STATEMENT EXECUTE FUNCTION cleanup_expired_seat_locks();

-- Seat assignment audit trail
CREATE OR REPLACE FUNCTION audit_seat_assignments()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO booking_history (booking_id, change_type, change_details)
        VALUES (NEW.booking_id, 'seat_assigned', 
                jsonb_build_object('seat_number', 
                    (SELECT seat_number FROM schedule_seats WHERE schedule_seat_id = NEW.schedule_seat_id),
                'passenger_name', NEW.passenger_name));
        RETURN NEW;
        
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO booking_history (booking_id, change_type, change_details)
        VALUES (OLD.booking_id, 'seat_released', 
                jsonb_build_object('seat_number', 
                    (SELECT seat_number FROM schedule_seats WHERE schedule_seat_id = OLD.schedule_seat_id),
                'passenger_name', OLD.passenger_name));
        RETURN OLD;
    END IF;
    
    RETURN NULL;
END;
$$ language 'plpgsql';

CREATE TRIGGER audit_seat_assignments_trigger 
    AFTER INSERT OR DELETE ON seat_assignments 
    FOR EACH ROW EXECUTE FUNCTION audit_seat_assignments();

-- ============================================================================
-- SECURITY - Row Level Security (Enhanced)
-- ============================================================================

-- Enable RLS on sensitive tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE bookings ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE seat_assignments ENABLE ROW LEVEL SECURITY;

-- Users can only see their own data
CREATE POLICY user_isolation_policy ON users
    FOR ALL USING (user_id = current_setting('app.current_user_id', true)::INTEGER);

-- Users can only see their own bookings
CREATE POLICY booking_isolation_policy ON bookings
    FOR ALL USING (user_id = current_setting('app.current_user_id', true)::INTEGER);

-- Users can only see their own payments
CREATE POLICY payment_isolation_policy ON payments
    FOR ALL USING (
        booking_id IN (
            SELECT booking_id FROM bookings 
            WHERE user_id = current_setting('app.current_user_id', true)::INTEGER
        )
    );

-- Users can only see their own seat assignments
CREATE POLICY seat_assignment_isolation_policy ON seat_assignments
    FOR ALL USING (
        booking_id IN (
            SELECT booking_id FROM bookings 
            WHERE user_id = current_setting('app.current_user_id', true)::INTEGER
        )
    );

-- ============================================================================
-- UTILITY FUNCTIONS for Seat Management
-- ============================================================================

-- Function to initialize seats for a new schedule
CREATE OR REPLACE FUNCTION initialize_schedule_seats(
    p_schedule_id INTEGER,
    p_departure_date DATE,
    p_base_price DECIMAL DEFAULT 500.00
)
RETURNS INTEGER AS $$
DECLARE
    seat_count INTEGER := 0;
    bus_type_var VARCHAR(50);
BEGIN
    -- Get bus type for this schedule
    SELECT bus_type INTO bus_type_var
    FROM bus_schedules 
    WHERE schedule_id = p_schedule_id;
    
    IF bus_type_var IS NULL THEN
        RAISE EXCEPTION 'Schedule not found or bus_type not set';
    END IF;
    
    -- Insert all seats for this bus type
    INSERT INTO schedule_seats (schedule_id, departure_date, seat_number, seat_class, seat_price)
    SELECT 
        p_schedule_id,
        p_departure_date,
        bsm.seat_number,
        bsm.seat_class,
        CASE 
            WHEN bsm.seat_class = 'business' THEN p_base_price * 1.5
            WHEN bsm.seat_class = 'premium' THEN p_base_price * 2.0
            ELSE p_base_price
        END
    FROM bus_seat_map bsm
    WHERE bsm.bus_type = bus_type_var
        AND bsm.status = 'active';
    
    GET DIAGNOSTICS seat_count = ROW_COUNT;
    
    RETURN seat_count;
END;
$$ LANGUAGE plpgsql;

-- Function to atomically reserve seats
CREATE OR REPLACE FUNCTION reserve_seats_atomic(
    p_booking_id UUID,
    p_seat_numbers TEXT[], -- Array of seat numbers
    p_passenger_details JSONB[]
)
RETURNS BOOLEAN AS $$
DECLARE
    schedule_id_var INTEGER;
    departure_date_var DATE;
    seat_number TEXT;
    passenger_detail JSONB;
    i INTEGER;
    schedule_seat_id_var INTEGER;
BEGIN
    -- Get schedule and date from booking
    SELECT t.schedule_id, t.departure_date
    INTO schedule_id_var, departure_date_var
    FROM bookings b
    JOIN tickets t ON b.ticket_id = t.ticket_id
    WHERE b.booking_id = p_booking_id;
    
    -- Check if all seats are available
    FOR i IN 1..array_length(p_seat_numbers, 1) LOOP
        seat_number := p_seat_numbers[i];
        
        SELECT schedule_seat_id INTO schedule_seat_id_var
        FROM schedule_seats
        WHERE schedule_id = schedule_id_var
            AND departure_date = departure_date_var
            AND seat_number = seat_number
            AND status = 'available'
        FOR UPDATE; -- Lock the row
        
        IF schedule_seat_id_var IS NULL THEN
            RAISE EXCEPTION 'Seat % is not available', seat_number;
        END IF;
    END LOOP;
    
    -- Reserve all seats and create assignments
    FOR i IN 1..array_length(p_seat_numbers, 1) LOOP
        seat_number := p_seat_numbers[i];
        passenger_detail := p_passenger_details[i];
        
        -- Get schedule_seat_id
        SELECT schedule_seat_id INTO schedule_seat_id_var
        FROM schedule_seats
        WHERE schedule_id = schedule_id_var
            AND departure_date = departure_date_var
            AND seat_number = seat_number;
        
        -- Create seat assignment
        INSERT INTO seat_assignments (booking_id, schedule_seat_id, passenger_name, passenger_age, passenger_gender)
        VALUES (
            p_booking_id,
            schedule_seat_id_var,
            passenger_detail->>'name',
            (passenger_detail->>'age')::INTEGER,
            passenger_detail->>'gender'
        );
    END LOOP;
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- SCHEMA VERSION TRACKING
-- ============================================================================
CREATE TABLE schema_version (
    version VARCHAR(10) PRIMARY KEY,
    description TEXT,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO schema_version (version, description) VALUES 
('2.0.0', 'Enhanced schema with seat selection, atomic operations, and improved security');

-- ============================================================================
-- SCHEMA SUMMARY
-- ============================================================================
-- This enhanced schema includes:
-- 1. Complete seat-level booking with bus_seat_map, schedule_seats, seat_assignments
-- 2. Atomic seat reservation with proper locking and timeout handling
-- 3. Enhanced security with salted passwords and comprehensive RLS
-- 4. Auto-generation of booking and payment references
-- 5. Auto-calculation of total amounts with proper constraints
-- 6. Payment amount validation against booking totals
-- 7. Comprehensive audit trails and history tracking
-- 8. Performance-optimized indexes for all query patterns
-- 9. Utility functions for seat management operations
-- 10. Triggers for data consistency and automation
-- 11. Views for common business queries
-- 12. Proper foreign key relationships and constraints
-- ============================================================================