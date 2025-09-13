import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class BusVisualizationTools:
    """Utilities for creating interactive bus system visualizations"""
    
    def __init__(self):
        # Color schemes
        self.route_colors = {
            'Route A': '#FF6B6B',
            'Route B': '#4ECDC4', 
            'Route C': '#45B7D1',
            'Route D': '#96CEB4',
            'Route E': '#FFEAA7'
        }
        
        self.status_colors = {
            'Normal': '#28a745',
            'Delayed': '#dc3545',
            'Early': '#ffc107',
            'Crowded': '#fd7e14',
            'Light Load': '#17a2b8'
        }
    
    def create_bus_map(self, bus_data, center_lat=23.0225, center_lon=72.5714):
        """Create interactive map showing bus positions"""
        df = pd.DataFrame(bus_data)
        
        fig = px.scatter_mapbox(
            df,
            lat="latitude",
            lon="longitude", 
            color="route",
            size="occupancy_percent",
            hover_name="bus_id",
            hover_data={
                "route": True,
                "occupancy_percent": True,
                "speed_kmh": ":.1f",
                "delay_minutes": ":.1f", 
                "status": True,
                "last_stop": True,
                "eta_minutes": True
            },
            color_discrete_map=self.route_colors,
            size_max=25,
            zoom=11,
            mapbox_style="open-street-map",
            height=600,
            title="Real-Time Bus Locations"
        )
        
        fig.update_layout(
            mapbox=dict(
                center=dict(lat=center_lat, lon=center_lon),
                style="open-street-map"
            ),
            showlegend=True
        )
        
        return fig
    
    def create_occupancy_heatmap(self, demand_data):
        """Create demand heatmap by hour and day"""
        if isinstance(demand_data, list):
            df = pd.DataFrame(demand_data)
        else:
            df = demand_data
        
        # Create pivot table for heatmap
        pivot_df = df.pivot_table(
            index='route', 
            columns='hour', 
            values='predicted_demand_percent',
            aggfunc='mean'
        )
        
        fig = px.imshow(
            pivot_df,
            labels=dict(x="Hour of Day", y="Route", color="Demand %"),
            x=list(range(24)),
            color_continuous_scale='YlOrRd',
            title="Hourly Demand Heatmap by Route"
        )
        
        fig.update_layout(height=400)
        return fig
    
    def create_performance_comparison(self, comparison_data):
        """Create before/after performance comparison charts"""
        if isinstance(comparison_data, list):
            df = pd.DataFrame(comparison_data)
        else:
            df = comparison_data
        
        metrics = ['avg_wait_time', 'avg_delay', 'fuel_efficiency', 'passenger_satisfaction']
        metric_labels = ['Wait Time (min)', 'Delay (min)', 'Fuel Efficiency (%)', 'Satisfaction (1-5)']
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=metric_labels,
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        for i, (metric, label) in enumerate(zip(metrics, metric_labels)):
            row = i // 2 + 1
            col = i % 2 + 1
            
            metric_data = df.groupby(['route', 'scenario'])[metric].mean().reset_index()
            
            for scenario in ['Before', 'After']:
                scenario_data = metric_data[metric_data['scenario'] == scenario]
                
                fig.add_trace(
                    go.Bar(
                        x=scenario_data['route'],
                        y=scenario_data[metric],
                        name=f'{scenario}' if i == 0 else f'{scenario}',
                        showlegend=i == 0,
                        marker_color='#ff7f7f' if scenario == 'Before' else '#90ee90'
                    ),
                    row=row, col=col
                )
        
        fig.update_layout(
            height=600,
            title_text="Performance Comparison: Before vs After Optimization",
            barmode='group'
        )
        
        return fig
    
    def create_real_time_metrics(self, bus_data):
        """Create real-time system metrics dashboard"""
        df = pd.DataFrame(bus_data)
        
        # Calculate key metrics
        avg_occupancy = df['occupancy_percent'].mean()
        avg_speed = df['speed_kmh'].mean()
        avg_delay = df['delay_minutes'].mean()
        on_time_percent = len(df[df['delay_minutes'].abs() <= 2]) / len(df) * 100
        
        # Create gauge charts
        fig = make_subplots(
            rows=2, cols=2,
            specs=[[{"type": "indicator"}, {"type": "indicator"}],
                   [{"type": "indicator"}, {"type": "indicator"}]],
            subplot_titles=["Average Occupancy", "Average Speed", "Average Delay", "On-Time Performance"]
        )
        
        # Occupancy gauge
        fig.add_trace(go.Indicator(
            mode="gauge+number+delta",
            value=avg_occupancy,
            title={'text': "Occupancy %"},
            delta={'reference': 70},
            gauge={'axis': {'range': [None, 100]},
                  'bar': {'color': "darkblue"},
                  'steps': [{'range': [0, 50], 'color': "lightgray"},
                           {'range': [50, 85], 'color': "gray"}],
                  'threshold': {'line': {'color': "red", 'width': 4},
                               'thickness': 0.75, 'value': 90}},
        ), row=1, col=1)
        
        # Speed gauge
        fig.add_trace(go.Indicator(
            mode="gauge+number+delta",
            value=avg_speed,
            title={'text': "Speed (km/h)"},
            delta={'reference': 30},
            gauge={'axis': {'range': [None, 50]},
                  'bar': {'color': "darkgreen"},
                  'steps': [{'range': [0, 20], 'color': "lightgray"},
                           {'range': [20, 35], 'color': "gray"}],
                  'threshold': {'line': {'color': "red", 'width': 4},
                               'thickness': 0.75, 'value': 40}},
        ), row=1, col=2)
        
        # Delay gauge
        fig.add_trace(go.Indicator(
            mode="gauge+number+delta",
            value=avg_delay,
            title={'text': "Delay (min)"},
            delta={'reference': 0},
            gauge={'axis': {'range': [-5, 15]},
                  'bar': {'color': "orange"},
                  'steps': [{'range': [-5, 2], 'color': "lightgray"},
                           {'range': [2, 5], 'color': "gray"}],
                  'threshold': {'line': {'color': "red", 'width': 4},
                               'thickness': 0.75, 'value': 8}},
        ), row=2, col=1)
        
        # On-time performance gauge
        fig.add_trace(go.Indicator(
            mode="gauge+number+delta",
            value=on_time_percent,
            title={'text': "On-Time %"},
            delta={'reference': 85},
            gauge={'axis': {'range': [None, 100]},
                  'bar': {'color': "purple"},
                  'steps': [{'range': [0, 70], 'color': "lightgray"},
                           {'range': [70, 90], 'color': "gray"}],
                  'threshold': {'line': {'color': "red", 'width': 4},
                               'thickness': 0.75, 'value': 95}},
        ), row=2, col=2)
        
        fig.update_layout(height=500, title_text="Real-Time System Metrics")
        return fig
    
    def create_route_performance_chart(self, historical_data):
        """Create route performance trends over time"""
        if isinstance(historical_data, list):
            df = pd.DataFrame(historical_data)
        else:
            df = historical_data
        
        # Create multi-line chart for different metrics
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            subplot_titles=['Daily Passengers', 'Efficiency & Delays'],
            vertical_spacing=0.1
        )
        
        # Group by date for daily trends
        daily_data = df.groupby('date').agg({
            'daily_passengers': 'sum',
            'efficiency_percent': 'mean',
            'avg_delay_minutes': 'mean'
        }).reset_index()
        
        # Daily passengers
        fig.add_trace(
            go.Scatter(
                x=daily_data['date'],
                y=daily_data['daily_passengers'],
                mode='lines+markers',
                name='Daily Passengers',
                line=dict(color='#1f77b4', width=2)
            ),
            row=1, col=1
        )
        
        # Efficiency
        fig.add_trace(
            go.Scatter(
                x=daily_data['date'],
                y=daily_data['efficiency_percent'],
                mode='lines+markers',
                name='Efficiency %',
                line=dict(color='#2ca02c', width=2),
                yaxis='y3'
            ),
            row=2, col=1
        )
        
        # Average delay
        fig.add_trace(
            go.Scatter(
                x=daily_data['date'],
                y=daily_data['avg_delay_minutes'],
                mode='lines+markers',
                name='Avg Delay (min)',
                line=dict(color='#d62728', width=2),
                yaxis='y3'
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            height=600,
            title_text="Historical Route Performance Trends",
            hovermode='x unified'
        )
        
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Passengers", row=1, col=1)
        fig.update_yaxes(title_text="Efficiency % / Delay (min)", row=2, col=1)
        
        return fig
    
    def create_demand_forecast_chart(self, forecast_data, actual_data=None):
        """Create demand forecast visualization"""
        if isinstance(forecast_data, list):
            df = pd.DataFrame(forecast_data)
        else:
            df = forecast_data
        
        fig = go.Figure()
        
        # Forecast by route
        for route in df['route'].unique():
            route_subset = df[df['route'] == route]
            try:
                route_data = route_subset.sort_values(by='datetime')
            except (KeyError, TypeError):
                route_data = route_subset
            
            fig.add_trace(go.Scatter(
                x=route_data['datetime'],
                y=route_data['predicted_demand_percent'],
                mode='lines+markers',
                name=f'{route} Forecast',
                line=dict(color=self.route_colors.get(route, '#333333')),
                hovertemplate='<b>%{fullData.name}</b><br>' +
                             'Time: %{x}<br>' +
                             'Demand: %{y:.1f}%<br>' +
                             '<extra></extra>'
            ))
        
        # Add actual data if provided
        if actual_data:
            if isinstance(actual_data, list):
                actual_df = pd.DataFrame(actual_data)
            else:
                actual_df = actual_data
            
            for route in actual_df['route'].unique():
                route_subset = actual_df[actual_df['route'] == route]
                try:
                    route_data = route_subset.sort_values(by='datetime')
                except (KeyError, TypeError):
                    route_data = route_subset
                
                fig.add_trace(go.Scatter(
                    x=route_data['datetime'],
                    y=route_data['actual_demand_percent'],
                    mode='markers',
                    name=f'{route} Actual',
                    marker=dict(
                        color=self.route_colors.get(route, '#333333'),
                        size=8,
                        symbol='x'
                    ),
                    hovertemplate='<b>%{fullData.name}</b><br>' +
                                 'Time: %{x}<br>' +
                                 'Actual: %{y:.1f}%<br>' +
                                 '<extra></extra>'
                ))
        
        fig.update_layout(
            title="24-Hour Demand Forecast by Route",
            xaxis_title="Time",
            yaxis_title="Demand (%)",
            height=500,
            hovermode='x unified',
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        return fig
    
    def create_alert_timeline(self, alerts_data):
        """Create alert timeline visualization"""
        if isinstance(alerts_data, list):
            df = pd.DataFrame(alerts_data)
        else:
            df = alerts_data
        
        # Map severity to colors and symbols
        severity_colors = {
            'High': '#dc3545',
            'Medium': '#ffc107', 
            'Low': '#28a745',
            'Info': '#17a2b8'
        }
        
        severity_symbols = {
            'High': 'triangle-up',
            'Medium': 'circle',
            'Low': 'square',
            'Info': 'diamond'
        }
        
        fig = go.Figure()
        
        for severity in df['severity'].unique():
            severity_data = df[df['severity'] == severity]
            
            fig.add_trace(go.Scatter(
                x=severity_data['timestamp'],
                y=[severity] * len(severity_data),
                mode='markers+text',
                name=f'{severity} Priority',
                marker=dict(
                    color=severity_colors.get(severity, '#333333'),
                    size=12,
                    symbol=severity_symbols.get(severity, 'circle')
                ),
                text=severity_data['message'],
                textposition='middle right',
                hovertemplate='<b>%{text}</b><br>' +
                             'Time: %{x}<br>' +
                             'Severity: %{y}<br>' +
                             '<extra></extra>'
            ))
        
        fig.update_layout(
            title="System Alerts Timeline",
            xaxis_title="Time", 
            yaxis_title="Alert Severity",
            height=400,
            showlegend=True
        )
        
        return fig

# Global instance for easy importing
visualization_tools = BusVisualizationTools()
