-- ============================================================================
-- Smart Bus Optimization System - Database Schema
-- ============================================================================
-- This schema supports comprehensive ticket booking and payment functionality
-- Created: September 2025
-- Database: PostgreSQL 
-- ============================================================================

-- Enable UUID extension for unique identifiers
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- USERS TABLE - User Management
-- ============================================================================
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(15) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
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
    
    -- Indexes
    CONSTRAINT valid_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    CONSTRAINT valid_phone CHECK (phone ~* '^\+?[1-9]\d{7,14}$')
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
    origin_stop_id INTEGER REFERENCES bus_stops(stop_id),
    destination_stop_id INTEGER REFERENCES bus_stops(stop_id),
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
-- BUS SCHEDULES TABLE - Scheduled departures
-- ============================================================================
CREATE TABLE bus_schedules (
    schedule_id SERIAL PRIMARY KEY,
    route_id INTEGER NOT NULL REFERENCES bus_routes(route_id) ON DELETE CASCADE,
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    bus_capacity INTEGER NOT NULL CHECK (bus_capacity > 0),
    bus_number VARCHAR(20),
    driver_name VARCHAR(100),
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
-- TICKETS TABLE - Available tickets for specific schedule and date
-- ============================================================================
CREATE TABLE tickets (
    ticket_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    schedule_id INTEGER NOT NULL REFERENCES bus_schedules(schedule_id) ON DELETE CASCADE,
    departure_date DATE NOT NULL,
    ticket_type VARCHAR(20) NOT NULL DEFAULT 'adult' CHECK (ticket_type IN ('adult', 'child', 'senior', 'student', 'disabled')),
    base_price DECIMAL(8, 2) NOT NULL CHECK (base_price >= 0),
    discount_percent DECIMAL(5, 2) DEFAULT 0 CHECK (discount_percent BETWEEN 0 AND 100),
    final_price DECIMAL(8, 2) GENERATED ALWAYS AS (base_price * (1 - discount_percent/100)) STORED,
    total_seats INTEGER NOT NULL CHECK (total_seats > 0),
    booked_seats INTEGER NOT NULL DEFAULT 0 CHECK (booked_seats >= 0),
    available_seats INTEGER GENERATED ALWAYS AS (total_seats - booked_seats) STORED,
    booking_window_hours INTEGER DEFAULT 168 CHECK (booking_window_hours > 0), -- 7 days default
    cancellation_allowed BOOLEAN DEFAULT TRUE,
    cancellation_fee_percent DECIMAL(5, 2) DEFAULT 10 CHECK (cancellation_fee_percent BETWEEN 0 AND 100),
    status VARCHAR(20) DEFAULT 'available' CHECK (status IN ('available', 'sold_out', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE (schedule_id, departure_date, ticket_type),
    CHECK (booked_seats <= total_seats),
    CHECK (departure_date >= CURRENT_DATE)
);

-- ============================================================================
-- BOOKINGS TABLE - Customer booking records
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (jsonb_array_length(passenger_details) = quantity)
);

-- ============================================================================
-- PAYMENTS TABLE - Payment processing records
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
    
    CHECK (refund_amount <= amount)
);

-- ============================================================================
-- BOOKING HISTORY TABLE - Audit trail for booking changes
-- ============================================================================
CREATE TABLE booking_history (
    history_id SERIAL PRIMARY KEY,
    booking_id UUID NOT NULL REFERENCES bookings(booking_id) ON DELETE CASCADE,
    changed_by INTEGER REFERENCES users(user_id),
    change_type VARCHAR(20) NOT NULL CHECK (change_type IN ('created', 'modified', 'cancelled', 'confirmed', 'refunded')),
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
    code VARCHAR(20) UNIQUE NOT NULL,
    description TEXT,
    discount_type VARCHAR(20) NOT NULL CHECK (discount_type IN ('percentage', 'fixed_amount')),
    discount_value DECIMAL(8, 2) NOT NULL CHECK (discount_value > 0),
    minimum_amount DECIMAL(8, 2) DEFAULT 0,
    maximum_discount DECIMAL(8, 2),
    usage_limit INTEGER CHECK (usage_limit > 0),
    used_count INTEGER DEFAULT 0 CHECK (used_count >= 0),
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL,
    applicable_routes JSONB DEFAULT '[]', -- Empty array means all routes
    applicable_users JSONB DEFAULT '[]', -- Empty array means all users
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'expired')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (valid_to >= valid_from),
    CHECK (used_count <= COALESCE(usage_limit, used_count + 1))
);

-- ============================================================================
-- INDEXES for Performance Optimization
-- ============================================================================

-- Users table indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_created_at ON users(created_at);

-- Bus stops indexes
CREATE INDEX idx_bus_stops_location ON bus_stops(latitude, longitude);
CREATE INDEX idx_bus_stops_city ON bus_stops(city);
CREATE INDEX idx_bus_stops_status ON bus_stops(status);

-- Bus routes indexes
CREATE INDEX idx_bus_routes_status ON bus_routes(status);
CREATE INDEX idx_bus_routes_origin ON bus_routes(origin_stop_id);
CREATE INDEX idx_bus_routes_destination ON bus_routes(destination_stop_id);

-- Route stops indexes
CREATE INDEX idx_route_stops_route ON route_stops(route_id);
CREATE INDEX idx_route_stops_stop ON route_stops(stop_id);
CREATE INDEX idx_route_stops_sequence ON route_stops(route_id, stop_sequence);

-- Bus schedules indexes
CREATE INDEX idx_bus_schedules_route ON bus_schedules(route_id);
CREATE INDEX idx_bus_schedules_departure ON bus_schedules(departure_time);
CREATE INDEX idx_bus_schedules_status ON bus_schedules(status);
CREATE INDEX idx_bus_schedules_effective ON bus_schedules(effective_from, effective_to);

-- Tickets indexes
CREATE INDEX idx_tickets_schedule_date ON tickets(schedule_id, departure_date);
CREATE INDEX idx_tickets_departure_date ON tickets(departure_date);
CREATE INDEX idx_tickets_available ON tickets(departure_date, status) WHERE status = 'available';
CREATE INDEX idx_tickets_type ON tickets(ticket_type);

-- Bookings indexes
CREATE INDEX idx_bookings_user ON bookings(user_id);
CREATE INDEX idx_bookings_ticket ON bookings(ticket_id);
CREATE INDEX idx_bookings_reference ON bookings(booking_reference);
CREATE INDEX idx_bookings_status ON bookings(status);
CREATE INDEX idx_bookings_date ON bookings(booking_date);
CREATE INDEX idx_bookings_user_status ON bookings(user_id, status);

-- Payments indexes
CREATE INDEX idx_payments_booking ON payments(booking_id);
CREATE INDEX idx_payments_reference ON payments(payment_reference);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_method ON payments(payment_method);
CREATE INDEX idx_payments_date ON payments(payment_date);
CREATE INDEX idx_payments_gateway_txn ON payments(gateway_transaction_id);

-- Booking history indexes
CREATE INDEX idx_booking_history_booking ON booking_history(booking_id);
CREATE INDEX idx_booking_history_date ON booking_history(change_date);
CREATE INDEX idx_booking_history_type ON booking_history(change_type);

-- Promotional codes indexes
CREATE INDEX idx_promo_codes_code ON promotional_codes(code);
CREATE INDEX idx_promo_codes_valid_dates ON promotional_codes(valid_from, valid_to);
CREATE INDEX idx_promo_codes_status ON promotional_codes(status);

-- ============================================================================
-- USEFUL VIEWS for Common Queries
-- ============================================================================

-- View for available tickets with route information
CREATE VIEW available_tickets_view AS
SELECT 
    t.ticket_id,
    t.departure_date,
    t.ticket_type,
    t.final_price,
    t.available_seats,
    t.cancellation_allowed,
    br.route_name,
    br.route_code,
    bs.departure_time,
    bs.arrival_time,
    bs.bus_capacity,
    origin.stop_name AS origin_stop,
    dest.stop_name AS destination_stop,
    br.total_distance_km,
    br.estimated_duration_minutes
FROM tickets t
JOIN bus_schedules bs ON t.schedule_id = bs.schedule_id
JOIN bus_routes br ON bs.route_id = br.route_id
JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
WHERE t.status = 'available' 
    AND t.departure_date >= CURRENT_DATE
    AND t.available_seats > 0
    AND bs.status = 'active'
    AND br.status = 'active';

-- View for booking details with payment information
CREATE VIEW booking_details_view AS
SELECT 
    b.booking_id,
    b.booking_reference,
    u.name AS passenger_name,
    u.email,
    u.phone,
    br.route_name,
    origin.stop_name AS origin_stop,
    dest.stop_name AS destination_stop,
    bs.departure_time,
    t.departure_date,
    b.quantity,
    b.total_amount,
    b.status AS booking_status,
    p.payment_method,
    p.status AS payment_status,
    p.amount AS payment_amount,
    b.booking_date
FROM bookings b
JOIN users u ON b.user_id = u.user_id
JOIN tickets t ON b.ticket_id = t.ticket_id
JOIN bus_schedules bs ON t.schedule_id = bs.schedule_id
JOIN bus_routes br ON bs.route_id = br.route_id
JOIN bus_stops origin ON br.origin_stop_id = origin.stop_id
JOIN bus_stops dest ON br.destination_stop_id = dest.stop_id
LEFT JOIN payments p ON b.booking_id = p.booking_id;

-- View for route analytics
CREATE VIEW route_analytics_view AS
SELECT 
    br.route_id,
    br.route_name,
    br.route_code,
    COUNT(DISTINCT bs.schedule_id) AS total_schedules,
    COUNT(DISTINCT t.ticket_id) AS total_tickets,
    COALESCE(SUM(t.booked_seats), 0) AS total_booked_seats,
    COALESCE(SUM(t.total_seats), 0) AS total_available_seats,
    CASE 
        WHEN SUM(t.total_seats) > 0 THEN 
            ROUND((SUM(t.booked_seats)::DECIMAL / SUM(t.total_seats)) * 100, 2)
        ELSE 0 
    END AS occupancy_rate,
    COUNT(DISTINCT b.booking_id) AS total_bookings,
    COALESCE(SUM(b.total_amount), 0) AS total_revenue
FROM bus_routes br
LEFT JOIN bus_schedules bs ON br.route_id = bs.route_id
LEFT JOIN tickets t ON bs.schedule_id = t.schedule_id
LEFT JOIN bookings b ON t.ticket_id = b.ticket_id AND b.status IN ('confirmed', 'completed')
WHERE br.status = 'active'
GROUP BY br.route_id, br.route_name, br.route_code;

-- ============================================================================
-- TRIGGERS for Automation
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

-- Generate booking reference automatically
CREATE OR REPLACE FUNCTION generate_booking_reference()
RETURNS TRIGGER AS $$
BEGIN
    NEW.booking_reference = 'BKG' || TO_CHAR(CURRENT_DATE, 'YYMMDD') || LPAD(nextval('booking_reference_seq')::TEXT, 6, '0');
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE SEQUENCE booking_reference_seq START 1;

CREATE TRIGGER generate_booking_ref BEFORE INSERT ON bookings 
    FOR EACH ROW EXECUTE FUNCTION generate_booking_reference();

-- Calculate total amount automatically
CREATE OR REPLACE FUNCTION calculate_booking_total()
RETURNS TRIGGER AS $$
BEGIN
    NEW.total_amount = (NEW.quantity * NEW.unit_price) + NEW.tax_amount + NEW.service_fee - NEW.discount_amount;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER calculate_booking_total_trigger BEFORE INSERT OR UPDATE ON bookings 
    FOR EACH ROW EXECUTE FUNCTION calculate_booking_total();

-- Generate payment reference automatically
CREATE OR REPLACE FUNCTION generate_payment_reference()
RETURNS TRIGGER AS $$
BEGIN
    NEW.payment_reference = 'PAY' || TO_CHAR(CURRENT_DATE, 'YYMMDD') || LPAD(nextval('payment_reference_seq')::TEXT, 8, '0');
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE SEQUENCE payment_reference_seq START 1;

CREATE TRIGGER generate_payment_ref BEFORE INSERT ON payments 
    FOR EACH ROW EXECUTE FUNCTION generate_payment_reference();

-- Update ticket availability when booking is made
CREATE OR REPLACE FUNCTION update_ticket_availability()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        -- Increase booked seats
        UPDATE tickets 
        SET booked_seats = booked_seats + NEW.quantity,
            status = CASE 
                WHEN booked_seats + NEW.quantity >= total_seats THEN 'sold_out'
                ELSE status
            END
        WHERE ticket_id = NEW.ticket_id;
        
        -- Log booking history
        INSERT INTO booking_history (booking_id, change_type, new_status, change_details)
        VALUES (NEW.booking_id, 'created', NEW.status, jsonb_build_object('quantity', NEW.quantity));
        
    ELSIF TG_OP = 'UPDATE' THEN
        -- Handle status changes
        IF OLD.status != NEW.status THEN
            -- If booking is cancelled, free up seats
            IF NEW.status = 'cancelled' AND OLD.status != 'cancelled' THEN
                UPDATE tickets 
                SET booked_seats = booked_seats - OLD.quantity,
                    status = CASE 
                        WHEN booked_seats - OLD.quantity < total_seats THEN 'available'
                        ELSE status
                    END
                WHERE ticket_id = OLD.ticket_id;
            END IF;
            
            -- Log status change
            INSERT INTO booking_history (booking_id, change_type, old_status, new_status)
            VALUES (NEW.booking_id, 'modified', OLD.status, NEW.status);
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_ticket_seats AFTER INSERT OR UPDATE ON bookings 
    FOR EACH ROW EXECUTE FUNCTION update_ticket_availability();

-- ============================================================================
-- SECURITY - Row Level Security (Optional but recommended)
-- ============================================================================

-- Enable RLS on sensitive tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE bookings ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;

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

-- ============================================================================
-- SCHEMA VALIDATION AND CONSTRAINTS SUMMARY
-- ============================================================================
-- This schema includes:
-- 1. Complete user management with validation
-- 2. Flexible route and schedule management
-- 3. Dynamic ticket inventory with real-time availability
-- 4. Comprehensive booking system with passenger details
-- 5. Full payment processing with multiple methods
-- 6. Audit trails and history tracking
-- 7. Promotional code system
-- 8. Performance-optimized indexes
-- 9. Useful views for common queries
-- 10. Automated triggers for data consistency
-- 11. Security policies for data isolation
-- 12. Proper foreign key relationships and constraints
-- 13. Data validation at database level
-- 14. Support for complex business rules
-- ============================================================================

-- Schema version tracking
CREATE TABLE schema_version (
    version VARCHAR(10) PRIMARY KEY,
    description TEXT,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO schema_version (version, description) VALUES 
('1.0.0', 'Initial comprehensive schema for ticket booking and payment system');

streamlit run app.py --server.port 8501