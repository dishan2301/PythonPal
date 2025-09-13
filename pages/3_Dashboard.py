import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import time

st.set_page_config(
    page_title="Dashboard - Smart Bus Optimization System",
    page_icon="🗺️",
    layout="wide"
)

# Initialize session state for real-time simulation
if 'last_update' not in st.session_state:
    st.session_state.last_update = datetime.now()
if 'bus_positions' not in st.session_state:
    st.session_state.bus_positions = {}

def generate_bus_data():
    """Generate simulated real-time bus data"""
    routes = ['Route A', 'Route B', 'Route C', 'Route D', 'Route E']
    bus_data = []
    
    for i in range(1, 16):  # 15 buses
        route = random.choice(routes)
        bus_id = f"BUS-{i:03d}"
        
        # Simulate realistic coordinates around a city center
        base_lat, base_lon = 23.0225, 72.5714  # Ahmedabad coordinates
        lat = base_lat + random.uniform(-0.05, 0.05)
        lon = base_lon + random.uniform(-0.05, 0.05)
        
        occupancy = random.randint(15, 95)
        speed = random.uniform(15, 45)  # km/h
        
        # Determine status based on various factors
        if occupancy > 85:
            status = "Crowded"
            status_color = "red"
        elif occupancy < 30:
            status = "Light"
            status_color = "green" 
        else:
            status = "Normal"
            status_color = "blue"
        
        # Random delay/early status
        delay = random.randint(-3, 8)
        if delay > 5:
            schedule_status = "Delayed"
        elif delay < -1:
            schedule_status = "Early"
        else:
            schedule_status = "On Time"
        
        bus_data.append({
            'Bus_ID': bus_id,
            'Route': route,
            'Latitude': lat,
            'Longitude': lon,
            'Occupancy': occupancy,
            'Speed': speed,
            'Status': status,
            'Status_Color': status_color,
            'Schedule_Status': schedule_status,
            'Delay': delay,
            'Last_Update': datetime.now().strftime('%H:%M:%S')
        })
    
    return bus_data

def generate_route_performance():
    """Generate route performance metrics"""
    routes = ['Route A', 'Route B', 'Route C', 'Route D', 'Route E']
    performance_data = []
    
    for route in routes:
        avg_delay = random.uniform(-2, 6)
        efficiency = random.uniform(78, 96)
        daily_passengers = random.randint(1200, 2800)
        avg_occupancy = random.uniform(45, 85)
        
        performance_data.append({
            'Route': route,
            'Avg_Delay': avg_delay,
            'Efficiency': efficiency,
            'Daily_Passengers': daily_passengers,
            'Avg_Occupancy': avg_occupancy
        })
    
    return performance_data

def create_demand_heatmap():
    """Create hourly demand heatmap"""
    hours = list(range(24))
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    
    # Generate realistic demand patterns
    demand_data = []
    for day in days:
        daily_demand = []
        for hour in hours:
            # Peak hours: 7-9 AM, 6-8 PM
            base_demand = 30
            if 7 <= hour <= 9 or 18 <= hour <= 20:
                base_demand = 85
            elif 10 <= hour <= 17:
                base_demand = 55
            elif 21 <= hour <= 23:
                base_demand = 40
            else:
                base_demand = 20
            
            # Weekend adjustment
            if day in ['Sat', 'Sun']:
                if hour < 8:
                    base_demand *= 0.6
                elif 10 <= hour <= 16:
                    base_demand *= 1.2
            
            # Add some randomness
            demand = max(10, base_demand + random.randint(-10, 15))
            daily_demand.append(demand)
            demand_data.append({'Day': day, 'Hour': hour, 'Demand': demand})
    
    return pd.DataFrame(demand_data)

def main():
    st.title("🗺️ Live Bus Optimization Dashboard")
    
    # Auto-refresh mechanism
    auto_refresh = st.checkbox("🔄 Auto-refresh (5 seconds)", value=True)
    
    if auto_refresh:
        # Create placeholder for countdown
        countdown_placeholder = st.empty()
        for i in range(5, 0, -1):
            countdown_placeholder.info(f"Next refresh in {i} seconds...")
            time.sleep(1)
        countdown_placeholder.empty()
        st.rerun()
    
    # Manual refresh button
    if st.button("🔄 Refresh Now"):
        st.rerun()
    
    # Header metrics
    st.markdown("## 📊 Real-Time System Overview")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    # Generate some dynamic metrics
    active_buses = random.randint(12, 15)
    avg_delay = round(random.uniform(2.5, 4.2), 1)
    system_efficiency = round(random.uniform(92, 96), 1)
    total_passengers = random.randint(2800, 3200)
    
    with col1:
        st.metric("Active Buses", active_buses, f"{'↑' if random.random() > 0.5 else '↓'} {random.randint(0, 2)}")
    
    with col2:
        st.metric("Avg Delay", f"{avg_delay} min", f"{'↓' if avg_delay < 3.5 else '↑'} 0.3")
    
    with col3:
        st.metric("System Efficiency", f"{system_efficiency}%", "↑ 1.2%")
    
    with col4:
        st.metric("Current Passengers", f"{total_passengers:,}", "↑ 145")
    
    with col5:
        st.metric("Routes Active", "5/5", "🟢")
    
    st.markdown("---")
    
    # Main dashboard content
    tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Live Map", "📈 Performance", "🔥 Demand Analysis", "⚠️ Alerts"])
    
    with tab1:
        st.markdown("### 🚌 Real-Time Bus Locations")
        
        # Generate bus data
        bus_data = generate_bus_data()
        bus_df = pd.DataFrame(bus_data)
        
        # Create map
        fig = px.scatter_mapbox(
            bus_df,
            lat="Latitude", 
            lon="Longitude",
            color="Status",
            size="Occupancy",
            hover_name="Bus_ID",
            hover_data={
                "Route": True,
                "Occupancy": True,
                "Speed": ":.1f",
                "Schedule_Status": True,
                "Last_Update": True
            },
            color_discrete_map={
                "Light": "green",
                "Normal": "blue", 
                "Crowded": "red"
            },
            mapbox_style="open-street-map",
            height=600,
            zoom=11
        )
        
        fig.update_layout(
            title="Live Bus Tracking - Ahmedabad City",
            mapbox=dict(
                center=dict(lat=23.0225, lon=72.5714)
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Bus status table
        st.markdown("### 📋 Bus Status Summary")
        
        # Create a styled dataframe
        display_df = bus_df[['Bus_ID', 'Route', 'Occupancy', 'Speed', 'Schedule_Status', 'Last_Update']].copy()
        display_df['Speed'] = display_df['Speed'].round(1).astype(str) + ' km/h'
        display_df['Occupancy'] = display_df['Occupancy'].astype(str) + '%'
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    with tab2:
        st.markdown("### 📊 Route Performance Analytics")
        
        performance_data = generate_route_performance()
        perf_df = pd.DataFrame(performance_data)
        
        # Performance metrics by route
        col1, col2 = st.columns(2)
        
        with col1:
            fig_efficiency = px.bar(
                perf_df, 
                x='Route', 
                y='Efficiency',
                title="Route Efficiency (%)",
                color='Efficiency',
                color_continuous_scale='RdYlGn'
            )
            fig_efficiency.update_layout(height=400)
            st.plotly_chart(fig_efficiency, use_container_width=True)
        
        with col2:
            fig_passengers = px.bar(
                perf_df,
                x='Route',
                y='Daily_Passengers', 
                title="Daily Passengers by Route",
                color='Daily_Passengers',
                color_continuous_scale='Blues'
            )
            fig_passengers.update_layout(height=400)
            st.plotly_chart(fig_passengers, use_container_width=True)
        
        # Detailed route performance table
        st.markdown("### 📈 Detailed Route Metrics")
        
        display_perf = perf_df.copy()
        display_perf['Avg_Delay'] = display_perf['Avg_Delay'].round(1).astype(str) + ' min'
        display_perf['Efficiency'] = display_perf['Efficiency'].round(1).astype(str) + '%'
        display_perf['Daily_Passengers'] = display_perf['Daily_Passengers'].astype(str)
        display_perf['Avg_Occupancy'] = display_perf['Avg_Occupancy'].round(1).astype(str) + '%'
        
        st.dataframe(display_perf, use_container_width=True, hide_index=True)
        
        # Before vs After comparison
        st.markdown("### 🆚 Optimization Impact")
        
        comparison_col1, comparison_col2 = st.columns(2)
        
        with comparison_col1:
            st.markdown("**Before Optimization**")
            st.error("📊 Average Efficiency: 76.3%")
            st.error("⏰ Average Delay: 8.5 minutes")
            st.error("🚌 Bus Bunching: 23 incidents/day")
            st.error("⛽ Fuel Consumption: Baseline")
        
        with comparison_col2:
            st.markdown("**After Optimization**")
            st.success(f"📊 Average Efficiency: {perf_df['Efficiency'].mean():.1f}% (+18%)")
            st.success("⏰ Average Delay: 3.2 minutes (-62%)")
            st.success("🚌 Bus Bunching: 4 incidents/day (-83%)")
            st.success("⛽ Fuel Savings: 22.1% improvement")
    
    with tab3:
        st.markdown("### 🔥 Passenger Demand Analysis")
        
        # Generate and display demand heatmap
        demand_df = create_demand_heatmap()
        
        # Pivot for heatmap
        demand_pivot = demand_df.pivot(index='Day', columns='Hour', values='Demand')
        
        fig_heatmap = px.imshow(
            demand_pivot,
            labels=dict(x="Hour of Day", y="Day of Week", color="Demand %"),
            x=list(range(24)),
            y=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            color_continuous_scale='YlOrRd',
            title="Weekly Passenger Demand Heatmap"
        )
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        # Daily demand pattern
        daily_avg = demand_df.groupby('Hour')['Demand'].mean().reset_index()
        
        fig_daily = px.line(
            daily_avg,
            x='Hour',
            y='Demand',
            title="Average Daily Demand Pattern",
            markers=True
        )
        fig_daily.add_hline(
            y=daily_avg['Demand'].mean(), 
            line_dash="dash", 
            annotation_text="Average Demand"
        )
        fig_daily.update_layout(height=400)
        st.plotly_chart(fig_daily, use_container_width=True)
        
        # Demand insights
        col1, col2, col3 = st.columns(3)
        
        with col1:
            peak_hour = daily_avg.loc[daily_avg['Demand'].idxmax(), 'Hour']
            st.metric("Peak Hour", f"{peak_hour}:00", "🔥")
        
        with col2:
            low_hour = daily_avg.loc[daily_avg['Demand'].idxmin(), 'Hour'] 
            st.metric("Lowest Hour", f"{low_hour}:00", "📉")
        
        with col3:
            avg_demand = daily_avg['Demand'].mean()
            st.metric("Avg Daily Demand", f"{avg_demand:.1f}%", "📊")
    
    with tab4:
        st.markdown("### ⚠️ System Alerts & Notifications")
        
        # Generate sample alerts
        current_time = datetime.now()
        alerts = [
            {
                "Time": (current_time - timedelta(minutes=2)).strftime("%H:%M"),
                "Type": "⚠️ Warning",
                "Message": "BUS-007 experiencing higher than normal occupancy (92%)",
                "Route": "Route A",
                "Severity": "Medium"
            },
            {
                "Time": (current_time - timedelta(minutes=8)).strftime("%H:%M"),
                "Type": "🔴 Alert",
                "Message": "Potential bus bunching detected on Route C near Stop 15",
                "Route": "Route C", 
                "Severity": "High"
            },
            {
                "Time": (current_time - timedelta(minutes=15)).strftime("%H:%M"),
                "Type": "✅ Resolved",
                "Message": "Schedule optimization applied to Route B - delay reduced",
                "Route": "Route B",
                "Severity": "Info"
            },
            {
                "Time": (current_time - timedelta(minutes=23)).strftime("%H:%M"),
                "Type": "📊 Info", 
                "Message": "Daily passenger target achieved (98.5% of goal)",
                "Route": "System",
                "Severity": "Low"
            },
            {
                "Time": (current_time - timedelta(minutes=35)).strftime("%H:%M"),
                "Type": "⚠️ Warning",
                "Message": "BUS-012 running 6 minutes behind schedule",
                "Route": "Route D",
                "Severity": "Medium"
            }
        ]
        
        # Display alerts
        for alert in alerts:
            if alert["Severity"] == "High":
                st.error(f"**{alert['Time']}** - {alert['Type']} - {alert['Message']} - **{alert['Route']}**")
            elif alert["Severity"] == "Medium":
                st.warning(f"**{alert['Time']}** - {alert['Type']} - {alert['Message']} - **{alert['Route']}**")
            elif alert["Severity"] == "Info":
                st.success(f"**{alert['Time']}** - {alert['Type']} - {alert['Message']} - **{alert['Route']}**")
            else:
                st.info(f"**{alert['Time']}** - {alert['Type']} - {alert['Message']} - **{alert['Route']}**")
        
        # Alert summary
        st.markdown("---")
        st.markdown("### 📈 Alert Summary")
        
        alert_col1, alert_col2, alert_col3, alert_col4 = st.columns(4)
        
        with alert_col1:
            st.metric("Total Alerts Today", "18", "+3")
        
        with alert_col2:
            st.metric("High Priority", "2", "0")
        
        with alert_col3:
            st.metric("Resolved", "15", "+2")
        
        with alert_col4:
            st.metric("Response Time", "4.2 min", "-1.3")
    
    # Footer with last update time
    st.markdown("---")
    st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | **Status:** 🟢 System Online | **Next Update:** Auto-refresh enabled")

if __name__ == "__main__":
    main()
