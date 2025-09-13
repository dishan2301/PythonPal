# Smart Bus Optimization System

## Overview

The Smart Bus Optimization System is a Streamlit-based web application designed to revolutionize urban public transportation through intelligent, data-driven solutions. The system addresses common challenges in Indian Tier-1 city bus systems, including bus bunching, underutilized trips, and static scheduling that doesn't adapt to real-world conditions.

The application provides real-time bus tracking, demand prediction, dynamic rescheduling, and comprehensive analytics through an interactive dashboard. Built as a hackathon prototype, it demonstrates how historical data, GPS updates, and machine learning can create smarter, adaptive bus schedules to improve passenger experience and operational efficiency.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for rapid prototyping and interactive web interface
- **Multi-page Structure**: Organized using Streamlit's native page routing with separate Python files for each section (About, Features, Dashboard, Future Scope, Contact)
- **Visualization**: Plotly for interactive charts, graphs, and real-time mapping
- **Styling**: Custom CSS embedded within Streamlit for enhanced UI/UX

### Data Management Architecture
- **Database System**: PostgreSQL database with comprehensive schema for ticket booking and payment processing
- **Data Generation**: Custom utility classes (`BusDataGenerator`, `BusVisualizationTools`) for simulating realistic bus operations
- **Real-time Simulation**: Session state management for maintaining bus positions and live updates
- **Data Models**: Pandas DataFrames for structured data handling and database query results
- **Database Utilities**: Complete database management layer with connection handling, CRUD operations, and business logic

### Component Architecture
- **Modular Design**: Separate utility modules for data generation (`utils/bus_data.py`), visualization (`utils/visualization.py`), and database operations (`utils/database.py`)
- **State Management**: Streamlit session state for maintaining real-time data continuity
- **Responsive Layout**: Multi-column layouts and wide page configuration for optimal dashboard experience

### Database Schema Architecture
- **Database System**: PostgreSQL with comprehensive relational schema
- **Schema Version**: 1.0.0 - Complete ticket booking and payment system
- **Tables**: 11 core tables with proper normalization and relationships
- **Views**: 3 optimized views for common query patterns
- **Triggers**: Automated data consistency and business logic enforcement
- **Security**: Row-level security policies and constraint validations

#### Core Tables Structure
1. **users** - User account management with authentication and profile data
   - Primary Key: `user_id` (SERIAL)
   - Unique constraints on `email` and `phone`
   - Password hashing, verification flags, and audit trails

2. **bus_stops** - Physical stop locations with geospatial data
   - Primary Key: `stop_id` (SERIAL)
   - Geospatial coordinates with validation constraints
   - Facilities metadata in JSONB format

3. **bus_routes** - Route definitions with origin/destination mapping
   - Primary Key: `route_id` (SERIAL)
   - Foreign keys to origin and destination stops
   - Distance, duration, and fare calculation parameters

4. **route_stops** - Junction table for route-stop relationships
   - Composite primary key: (`route_id`, `stop_id`)
   - Stop sequence ordering and timing offsets
   - Progressive fare calculation from origin

5. **bus_schedules** - Scheduled departures with capacity planning
   - Primary Key: `schedule_id` (SERIAL)
   - Time-based scheduling with day-of-week patterns
   - Bus capacity and driver assignment

6. **tickets** - Dynamic ticket inventory with pricing
   - Primary Key: `ticket_id` (UUID)
   - Real-time availability tracking with generated columns
   - Multi-tier pricing (adult, child, senior, student)

7. **bookings** - Customer booking records with passenger details
   - Primary Key: `booking_id` (UUID)
   - Auto-generated booking references
   - JSONB passenger details with validation

8. **payments** - Payment processing and transaction records
   - Primary Key: `payment_id` (UUID)
   - Multi-gateway support with response logging
   - Refund tracking and reconciliation

9. **booking_history** - Audit trail for all booking changes
   - Complete change tracking with timestamps
   - User attribution and change reason logging

10. **promotional_codes** - Discount code management
    - Usage limits and validity date ranges
    - Flexible discount types (percentage/fixed amount)

#### Database Views
1. **available_tickets_view** - Real-time ticket availability with route details
2. **booking_details_view** - Complete booking information with payment status
3. **route_analytics_view** - Route performance metrics and occupancy rates

#### Database Triggers and Functions
- **Automatic Reference Generation**: Booking and payment reference numbers
- **Total Calculation**: Automated booking total computation
- **Inventory Management**: Real-time ticket availability updates
- **Audit Trail**: Comprehensive change logging
- **Data Validation**: Business rule enforcement

### Simulation Engine
- **Bus Fleet Management**: Simulated fleet with multiple routes, realistic GPS coordinates, and operational parameters
- **Real-time Updates**: Time-based position updates with realistic movement patterns
- **Performance Metrics**: Dynamic calculation of occupancy rates, delays, speed, and operational status

## External Dependencies

### Core Framework Dependencies
- **Streamlit**: Web application framework for the entire user interface
- **Pandas**: Data manipulation and analysis library
- **NumPy**: Numerical computing for data generation and calculations

### Database Dependencies
- **PostgreSQL**: Primary database system (via Replit's built-in database service)
- **psycopg2-binary**: PostgreSQL adapter for Python with optimized performance
- **DATABASE_URL**: Environment variable for database connection string

### Visualization Libraries
- **Plotly Express**: High-level plotting interface for quick visualizations
- **Plotly Graph Objects**: Low-level plotting for custom interactive charts and maps

### Utility Libraries
- **datetime/timedelta**: Time-based calculations and scheduling
- **random**: Data simulation and realistic variation generation
- **re**: Regular expression validation for contact forms
- **math**: Mathematical calculations for coordinate generation and route planning
- **json**: JSON data handling for passenger details and metadata
- **uuid**: Unique identifier generation for bookings and payments
- **hashlib**: Password hashing and security utilities
- **logging**: Application logging and debugging

### Database Management Tools
- **database_schema.sql**: Complete PostgreSQL schema with all tables, views, and triggers
- **init_database.py**: Database initialization script with sample data generation
- **test_database.py**: Comprehensive database testing and validation script
- **utils/database.py**: Database utility functions and connection management

### Future Integration Capabilities
- **GPS/Mapping APIs**: Framework ready for integration with real GPS tracking systems
- **Machine Learning Libraries**: Architecture supports scikit-learn or TensorFlow integration for advanced demand prediction
- **External Transit APIs**: Designed to integrate with city transportation management systems
- **Payment Gateways**: Support for Razorpay, PayTM, PhonePe, GPay, and other Indian payment systems