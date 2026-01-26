import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time

# Configure page
st.set_page_config(
    page_title="Smart Bus Optimization System",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
    }
    .feature-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e1e5e9;
        margin: 0.5rem 0;
    }
    .metric-card {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 0.5rem;
        color: white;
        text-align: center;
    }
    .cta-button {
        background: #1f77b4;
        color: white;
        padding: 0.75rem 2rem;
        border-radius: 0.5rem;
        text-decoration: none;
        display: inline-block;
        margin: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<div class="main-header">', unsafe_allow_html=True)
    st.title("🌍 Smart Bus Optimization System")
    st.markdown("### Making City Buses Smarter, Faster, and Passenger-Friendly")
    st.markdown("**Real-time scheduling • Reduced waiting time • Sustainable mobility**")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Hero section with metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Active Buses", "125", "↑ 12%")
    with col2:
        st.metric("Avg Wait Time", "8.2 min", "↓ 23%")
    with col3:
        st.metric("Route Efficiency", "94.7%", "↑ 18%")
    with col4:
        st.metric("Passenger Satisfaction", "4.6/5", "↑ 0.3")
    
    st.markdown("---")
    
    # Call to Action buttons
    st.markdown("## Quick Actions")
    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
    
    with col1:
        if st.button("🎫 Book Tickets", use_container_width=True, key="main_booking"):
            st.switch_page("pages/6_Book_Tickets.py")
    
    with col2:
        if st.button("🎟️ My Bookings", use_container_width=True, key="main_my_bookings"):
            st.switch_page("pages/8_My_Bookings.py")
    
    with col3:
        if st.button("🗺️ Track Live Buses", use_container_width=True, key="main_dashboard"):
            st.switch_page("pages/3_Dashboard.py")
    
    with col4:
        if st.button("📊 View Analytics", use_container_width=True, key="main_analytics"):
            st.switch_page("pages/2_Features.py")
    
    with col5:
        if st.button("🔍 Website Explorer", use_container_width=True, key="main_explorer"):
            st.switch_page("pages/9_Website_Explorer.py")
    
    # Quick overview
    st.markdown("## System Overview")
    
    # Live status simulation
    status_container = st.container()
    with status_container:
        st.markdown("### 🔴 Live System Status")
        
        # Simulate real-time updates
        if 'last_update' not in st.session_state:
            st.session_state.last_update = datetime.now()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info("🟢 System Online")
            st.write(f"Last Update: {datetime.now().strftime('%H:%M:%S')}")
        
        with col2:
            # Simulate bus count changes
            bus_count = np.random.randint(120, 130)
            st.success(f"🚌 {bus_count} Buses Active")
            
        with col3:
            # Simulate optimization status
            routes_optimized = np.random.randint(45, 52)
            st.warning(f"⚡ {routes_optimized}/52 Routes Optimized")
    
    # Auto refresh every 5 seconds
    if st.button("🔄 Refresh Status"):
        st.rerun()
    
    # Problem we solve
    st.markdown("## The Challenge We Address")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### Current Problems:
        - 🚌 **Bus Bunching**: Multiple buses arrive together
        - ⏰ **Unpredictable Schedules**: Static timing doesn't adapt
        - 📉 **Low Efficiency**: Empty buses during off-peak hours
        - 😤 **Passenger Frustration**: Long waiting times
        - 🌡️ **Environmental Impact**: Wasted fuel and emissions
        """)
    
    with col2:
        st.markdown("""
        ### Our Solution:
        - 🤖 **AI-Powered Scheduling**: Dynamic route optimization
        - 📱 **Real-Time Tracking**: Live bus locations and ETA
        - 📊 **Demand Prediction**: Forecast passenger needs
        - ⚡ **Instant Adaptation**: Quick response to disruptions
        - 🌱 **Sustainable**: Reduced fuel consumption
        """)
    
    # Quick stats
    st.markdown("## Impact Demonstration")
    
    # Create sample before/after comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Before Optimization")
        st.error("❌ Average wait time: 15.2 minutes")
        st.error("❌ Bus bunching incidents: 23/day")
        st.error("❌ Route efficiency: 76.3%")
        st.error("❌ Fuel wastage: 18.5%")
    
    with col2:
        st.markdown("### After Optimization")
        st.success("✅ Average wait time: 8.2 minutes")
        st.success("✅ Bus bunching incidents: 4/day")
        st.success("✅ Route efficiency: 94.7%")
        st.success("✅ Fuel savings: 22.1%")
    
    # Navigation helper
    st.markdown("---")
    st.markdown("## Explore More")
    
    nav_col1, nav_col2, nav_col3, nav_col4, nav_col5, nav_col6, nav_col7 = st.columns(7)
    
    with nav_col1:
        if st.button("📖 About Us", use_container_width=True, key="nav_about"):
            st.switch_page("pages/1_About.py")
    
    with nav_col2:
        if st.button("⚡ Features", use_container_width=True, key="nav_features"):
            st.switch_page("pages/2_Features.py")
    
    with nav_col3:
        if st.button("🎫 Book Tickets", use_container_width=True, key="nav_booking"):
            st.switch_page("pages/6_Book_Tickets.py")
    
    with nav_col4:
        if st.button("🎟️ My Bookings", use_container_width=True, key="nav_my_bookings"):
            st.switch_page("pages/8_My_Bookings.py")
    
    with nav_col5:
        if st.button("🚀 Future Scope", use_container_width=True, key="nav_future"):
            st.switch_page("pages/4_Future_Scope.py")
    
    with nav_col6:
        if st.button("🔍 Website Explorer", use_container_width=True, key="nav_explorer"):
            st.switch_page("pages/9_Website_Explorer.py")
    
    with nav_col7:
        if st.button("📬 Contact", use_container_width=True, key="nav_contact"):
            st.switch_page("pages/5_Contact.py")

if __name__ == "__main__":
    main()
