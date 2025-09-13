import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

st.set_page_config(
    page_title="Features - Smart Bus Optimization System",
    page_icon="⚡",
    layout="wide"
)

def generate_sample_data():
    """Generate sample data for demonstrations"""
    # Bus performance data
    hours = list(range(24))
    demand = [20 + 30*np.sin(2*np.pi*h/24 + np.pi/4) + 15*np.sin(2*np.pi*h/12) + random.randint(-5, 5) for h in hours]
    occupancy = [max(10, min(95, d + random.randint(-10, 10))) for d in demand]
    
    return hours, demand, occupancy

def main():
    st.title("⚡ Key Features")
    
    st.markdown("""
    Our Smart Bus Optimization System combines cutting-edge technology with practical urban transportation needs. 
    Explore the key features that make our system revolutionary.
    """)
    
    # Feature overview
    features = [
        {
            "title": "📊 Data-Driven Insights",
            "description": "Uses ticket sales, passenger counts & GPS logs",
            "details": "Our system analyzes multiple data sources including historical ticket sales, real-time passenger counting, GPS tracking logs, and traffic patterns to provide comprehensive insights into transportation dynamics."
        },
        {
            "title": "🚌 Real-Time Bus Tracking", 
            "description": "Simulated live updates with location & occupancy",
            "details": "Track every bus in real-time with precise GPS coordinates, current passenger count, estimated arrival times, and route adherence status."
        },
        {
            "title": "🛠 Problem Fixing",
            "description": "Dynamic rescheduling to avoid bunching & empty trips", 
            "details": "Intelligent algorithms automatically detect and resolve bus bunching, optimize empty trip reduction, and dynamically adjust schedules based on real-time conditions."
        },
        {
            "title": "🤖 Demand Prediction",
            "description": "Simple ML/time-series forecasting for ridership",
            "details": "Machine learning models predict passenger demand patterns using historical data, weather conditions, events, and seasonal trends to optimize service levels."
        },
        {
            "title": "📉 Before vs After View", 
            "description": "Compare original vs optimized schedules",
            "details": "Visual comparison tools show the impact of optimization with clear metrics on efficiency improvements, cost savings, and passenger satisfaction."
        },
        {
            "title": "📍 Dashboard UI",
            "description": "Interactive maps, charts & alerts",
            "details": "Comprehensive dashboard with interactive maps, real-time charts, performance metrics, and intelligent alerts for system operators and planners."
        }
    ]
    
    # Feature details with expandable sections
    st.markdown("## 🔍 Feature Deep Dive")
    
    for i, feature in enumerate(features):
        with st.expander(f"{feature['title']}", expanded=i==0):
            st.markdown(f"**{feature['description']}**")
            st.write(feature['details'])
            
            # Add specific demonstrations for each feature
            if i == 0:  # Data-driven insights
                st.markdown("### Sample Data Sources")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Daily Tickets Sold", "45,678", "+12%")
                    st.metric("GPS Data Points", "2.1M", "Real-time")
                
                with col2:
                    st.metric("Passenger Counts", "38,901", "Live")
                    st.metric("Route Coverage", "52 Routes", "100%")
                
                with col3:
                    st.metric("Data Accuracy", "98.7%", "+2.1%")
                    st.metric("Processing Speed", "< 500ms", "Real-time")
            
            elif i == 1:  # Real-time tracking
                st.markdown("### Live Tracking Simulation")
                
                # Create sample bus tracking data
                tracking_data = {
                    'Bus_ID': ['BUS-001', 'BUS-002', 'BUS-003', 'BUS-004', 'BUS-005'],
                    'Route': ['Route A', 'Route B', 'Route A', 'Route C', 'Route B'],
                    'Current_Stop': ['Stop 12', 'Stop 8', 'Stop 15', 'Stop 5', 'Stop 11'],
                    'Occupancy': [67, 23, 89, 45, 78],
                    'Status': ['On Time', 'Delayed', 'On Time', 'Early', 'On Time'],
                    'ETA_Next_Stop': ['3 min', '7 min', '2 min', '5 min', '4 min']
                }
                
                df = pd.DataFrame(tracking_data)
                
                # Color code status
                def color_status(val):
                    if val == 'On Time':
                        return 'background-color: #d4edda; color: #155724'
                    elif val == 'Delayed':
                        return 'background-color: #f8d7da; color: #721c24'
                    else:  # Early
                        return 'background-color: #fff3cd; color: #856404'
                
                styled_df = df.style.applymap(color_status, subset=['Status'])
                st.dataframe(styled_df, use_container_width=True)
            
            elif i == 2:  # Problem fixing
                st.markdown("### Optimization Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Before Optimization**")
                    st.error("🔴 Bus Bunching: 23 incidents/day")
                    st.error("🔴 Empty Trips: 18% of total trips")
                    st.error("🔴 Average Delay: 8.5 minutes")
                    st.error("🔴 Fuel Wastage: 15.2%")
                
                with col2:
                    st.markdown("**After Optimization**")
                    st.success("🟢 Bus Bunching: 4 incidents/day (-83%)")
                    st.success("🟢 Empty Trips: 7% of total trips (-61%)")
                    st.success("🟢 Average Delay: 3.2 minutes (-62%)")
                    st.success("🟢 Fuel Savings: 22.1% improvement")
            
            elif i == 3:  # Demand prediction
                st.markdown("### Demand Forecasting Visualization")
                
                hours, demand, occupancy = generate_sample_data()
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=hours, y=demand,
                    mode='lines+markers',
                    name='Predicted Demand',
                    line=dict(color='#1f77b4', width=3)
                ))
                fig.add_trace(go.Scatter(
                    x=hours, y=occupancy,
                    mode='lines+markers', 
                    name='Actual Occupancy',
                    line=dict(color='#ff7f0e', width=2, dash='dash')
                ))
                
                fig.update_layout(
                    title="24-Hour Demand Prediction vs Reality",
                    xaxis_title="Hour of Day",
                    yaxis_title="Passenger Load (%)",
                    height=400
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Prediction Accuracy", "94.2%", "+2.3%")
                with col2:
                    st.metric("Forecast Horizon", "24 hours", "Real-time updates")
    
    st.markdown("---")
    
    # Interactive feature comparison
    st.markdown("## 🆚 System Comparison")
    
    comparison_data = {
        'Metric': [
            'Average Wait Time', 
            'Bus Bunching Events', 
            'Route Efficiency', 
            'Fuel Consumption',
            'Passenger Satisfaction',
            'Schedule Adherence',
            'Operating Cost',
            'Environmental Impact'
        ],
        'Traditional System': [
            '15.2 min',
            '23/day', 
            '76.3%',
            'Baseline',
            '3.2/5',
            '78.5%',
            '₹2.5M/month',
            'High emissions'
        ],
        'Smart Optimized System': [
            '8.2 min (-46%)',
            '4/day (-83%)',
            '94.7% (+24%)', 
            '-22.1%',
            '4.6/5 (+44%)',
            '96.8% (+23%)',
            '₹2.1M/month (-16%)',
            'Reduced by 18%'
        ],
        'Improvement': [
            '46% better',
            '83% reduction',
            '24% increase',
            '22% savings',
            '44% increase', 
            '23% improvement',
            '16% cost reduction',
            '18% emission cut'
        ]
    }
    
    comparison_df = pd.DataFrame(comparison_data)
    st.dataframe(comparison_df, use_container_width=True, hide_index=True)
    
    # Performance metrics dashboard
    st.markdown("---")
    st.markdown("## 📊 Live Performance Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "System Uptime",
            "99.7%",
            "0.2%",
            help="Percentage of time the optimization system is operational"
        )
    
    with col2:
        st.metric(
            "Data Processing Speed", 
            "342ms",
            "-58ms",
            help="Average time to process real-time updates"
        )
    
    with col3:
        st.metric(
            "Routes Optimized",
            "48/52",
            "+3",
            help="Number of routes currently under optimization"
        )
    
    with col4:
        st.metric(
            "Daily Optimizations",
            "1,247",
            "+89",
            help="Number of schedule adjustments made today"
        )
    
    # Feature benefits summary
    st.markdown("---")
    st.markdown("## 🎯 Key Benefits Summary")
    
    benefit_col1, benefit_col2, benefit_col3 = st.columns(3)
    
    with benefit_col1:
        st.markdown("""
        ### 🚀 Operational Excellence
        - **Real-time optimization** of all routes
        - **Predictive maintenance** scheduling
        - **Dynamic resource allocation**
        - **Automated problem detection**
        """)
    
    with benefit_col2:
        st.markdown("""
        ### 💰 Cost Efficiency  
        - **22% fuel savings** through optimization
        - **16% reduction** in operating costs
        - **Minimized empty trips** and deadheading
        - **Optimized fleet utilization**
        """)
    
    with benefit_col3:
        st.markdown("""
        ### 😊 Passenger Satisfaction
        - **46% shorter wait times** on average
        - **Real-time arrival information**
        - **More reliable service** delivery
        - **Better route coverage** optimization
        """)
    
    # Navigation
    st.markdown("---")
    st.markdown("## 🔍 Explore More")
    
    nav_col1, nav_col2, nav_col3 = st.columns(3)
    
    with nav_col1:
        if st.button("🗺️ View Live Dashboard", use_container_width=True):
            st.switch_page("pages/3_Dashboard.py")
    
    with nav_col2:
        if st.button("🚀 Future Roadmap", use_container_width=True):
            st.switch_page("pages/4_Future_Scope.py")
    
    with nav_col3:
        if st.button("🏠 Back to Home", use_container_width=True):
            st.switch_page("app.py")

if __name__ == "__main__":
    main()
