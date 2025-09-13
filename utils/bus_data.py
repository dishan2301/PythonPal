import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import math

class BusDataGenerator:
    """Generate realistic bus operation data for demonstration"""
    
    def __init__(self, seed=42):
        random.seed(seed)
        np.random.seed(seed)
        
        # Define city parameters (Ahmedabad)
        self.city_center = {'lat': 23.0225, 'lon': 72.5714}
        self.city_radius = 0.1  # degrees (~11km radius)
        
        # Define routes
        self.routes = {
            'Route A': {'color': '#FF6B6B', 'stops': 18, 'length_km': 15.2},
            'Route B': {'color': '#4ECDC4', 'stops': 22, 'length_km': 18.7},
            'Route C': {'color': '#45B7D1', 'stops': 16, 'length_km': 12.8},
            'Route D': {'color': '#96CEB4', 'stops': 20, 'length_km': 16.5},
            'Route E': {'color': '#FFEAA7', 'stops': 14, 'length_km': 11.3}
        }
        
        # Bus fleet
        self.buses_per_route = 3
        self.total_buses = len(self.routes) * self.buses_per_route
    
    def generate_bus_positions(self, current_time=None):
        """Generate current bus positions with realistic movement patterns"""
        if current_time is None:
            current_time = datetime.now()
        
        buses = []
        bus_id = 1
        
        for route_name, route_info in self.routes.items():
            for bus_num in range(self.buses_per_route):
                # Generate position along route
                progress = random.uniform(0, 1)  # Position along route (0-1)
                
                # Create realistic coordinates
                angle = random.uniform(0, 2 * math.pi)
                distance = random.uniform(0.01, self.city_radius)
                
                lat = self.city_center['lat'] + distance * math.cos(angle)
                lon = self.city_center['lon'] + distance * math.sin(angle)
                
                # Generate realistic metrics
                occupancy = self._generate_occupancy(current_time, route_name)
                speed = self._generate_speed(current_time, occupancy)
                delay = self._generate_delay()
                
                buses.append({
                    'bus_id': f'BUS-{bus_id:03d}',
                    'route': route_name,
                    'latitude': lat,
                    'longitude': lon,
                    'occupancy_percent': occupancy,
                    'speed_kmh': speed,
                    'delay_minutes': delay,
                    'last_stop': f'Stop {random.randint(1, route_info["stops"])}',
                    'next_stop': f'Stop {random.randint(1, route_info["stops"])}',
                    'eta_minutes': random.randint(2, 8),
                    'status': self._determine_status(occupancy, delay),
                    'timestamp': current_time
                })
                
                bus_id += 1
        
        return buses
    
    def _generate_occupancy(self, current_time, route_name):
        """Generate realistic occupancy based on time and route"""
        hour = current_time.hour
        
        # Base occupancy patterns
        if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak hours
            base_occupancy = random.uniform(60, 90)
        elif 10 <= hour <= 16:  # Off-peak day
            base_occupancy = random.uniform(30, 60)
        elif 20 <= hour <= 22:  # Evening
            base_occupancy = random.uniform(40, 70)
        else:  # Night/early morning
            base_occupancy = random.uniform(10, 35)
        
        # Route-specific adjustments
        route_multipliers = {
            'Route A': 1.1,  # Popular route
            'Route B': 0.9,  # Less popular
            'Route C': 1.0,  # Average
            'Route D': 1.05, # Slightly popular
            'Route E': 0.85  # Least popular
        }
        
        occupancy = base_occupancy * route_multipliers.get(route_name, 1.0)
        return min(95, max(5, occupancy + random.uniform(-10, 10)))
    
    def _generate_speed(self, current_time, occupancy):
        """Generate realistic speed based on time and occupancy"""
        hour = current_time.hour
        
        # Base speed (traffic conditions)
        if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak hours
            base_speed = random.uniform(15, 25)
        elif 10 <= hour <= 16:  # Moderate traffic
            base_speed = random.uniform(25, 35)
        else:  # Light traffic
            base_speed = random.uniform(30, 45)
        
        # Occupancy impact (more passengers = more stops = slower)
        if occupancy > 80:
            base_speed *= 0.8
        elif occupancy > 60:
            base_speed *= 0.9
        
        return max(5, base_speed + random.uniform(-5, 5))
    
    def _generate_delay(self):
        """Generate realistic delay patterns"""
        # 70% on time, 20% delayed, 10% early
        rand = random.random()
        if rand < 0.7:  # On time
            return random.uniform(-1, 2)
        elif rand < 0.9:  # Delayed
            return random.uniform(2, 12)
        else:  # Early
            return random.uniform(-5, -1)
    
    def _determine_status(self, occupancy, delay):
        """Determine bus status based on occupancy and delay"""
        if occupancy > 85:
            return 'Crowded'
        elif delay > 5:
            return 'Delayed'
        elif delay < -2:
            return 'Early'
        elif occupancy < 20:
            return 'Light Load'
        else:
            return 'Normal'
    
    def generate_historical_data(self, days=30):
        """Generate historical performance data"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        data = []
        current = start_date
        
        while current <= end_date:
            for route_name in self.routes.keys():
                # Daily metrics for each route
                avg_delay = random.uniform(-1, 8)
                efficiency = random.uniform(75, 95)
                daily_passengers = random.randint(800, 2500)
                fuel_consumption = random.uniform(80, 120)  # liters
                
                data.append({
                    'date': current.date(),
                    'route': route_name,
                    'avg_delay_minutes': avg_delay,
                    'efficiency_percent': efficiency,
                    'daily_passengers': daily_passengers,
                    'fuel_consumption_liters': fuel_consumption,
                    'total_trips': random.randint(45, 65),
                    'cancelled_trips': random.randint(0, 3),
                    'passenger_complaints': random.randint(0, 5)
                })
            
            current += timedelta(days=1)
        
        return pd.DataFrame(data)
    
    def generate_demand_forecast(self, hours_ahead=24):
        """Generate demand forecast data"""
        current_time = datetime.now()
        forecast_data = []
        
        for hour_offset in range(hours_ahead):
            forecast_time = current_time + timedelta(hours=hour_offset)
            hour = forecast_time.hour
            weekday = forecast_time.weekday()
            
            # Base demand pattern
            if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak
                base_demand = random.uniform(80, 95)
            elif 10 <= hour <= 16:  # Daytime
                base_demand = random.uniform(50, 70)
            elif 20 <= hour <= 22:  # Evening
                base_demand = random.uniform(40, 60)
            else:  # Night/early morning
                base_demand = random.uniform(15, 35)
            
            # Weekend adjustments
            if weekday >= 5:  # Weekend
                if hour < 9:
                    base_demand *= 0.6
                elif 10 <= hour <= 16:
                    base_demand *= 1.3
            
            for route_name in self.routes.keys():
                route_demand = base_demand * random.uniform(0.8, 1.2)
                
                forecast_data.append({
                    'datetime': forecast_time,
                    'hour': hour,
                    'route': route_name,
                    'predicted_demand_percent': min(100, max(10, route_demand)),
                    'confidence': random.uniform(85, 98)
                })
        
        return pd.DataFrame(forecast_data)
    
    def generate_route_optimization_comparison(self):
        """Generate before/after optimization comparison"""
        comparison_data = []
        
        for route_name, route_info in self.routes.items():
            # Before optimization
            before_data = {
                'route': route_name,
                'scenario': 'Before',
                'avg_wait_time': random.uniform(12, 18),
                'avg_delay': random.uniform(6, 12),
                'fuel_efficiency': random.uniform(65, 78),
                'passenger_satisfaction': random.uniform(3.0, 3.8),
                'bunching_incidents': random.randint(15, 25),
                'empty_trips_percent': random.uniform(15, 25)
            }
            
            # After optimization (improved metrics)
            after_data = {
                'route': route_name,
                'scenario': 'After',
                'avg_wait_time': before_data['avg_wait_time'] * random.uniform(0.4, 0.6),
                'avg_delay': before_data['avg_delay'] * random.uniform(0.3, 0.5),
                'fuel_efficiency': before_data['fuel_efficiency'] * random.uniform(1.15, 1.25),
                'passenger_satisfaction': before_data['passenger_satisfaction'] * random.uniform(1.2, 1.4),
                'bunching_incidents': int(before_data['bunching_incidents'] * random.uniform(0.2, 0.4)),
                'empty_trips_percent': before_data['empty_trips_percent'] * random.uniform(0.3, 0.5)
            }
            
            comparison_data.extend([before_data, after_data])
        
        return pd.DataFrame(comparison_data)

# Global instance for easy importing
bus_data_generator = BusDataGenerator()
