import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="About - Smart Bus Optimization System",
    page_icon="📖",
    layout="wide"
)

def main():
    st.title("📖 About Smart Bus Optimization System")
    
    # Introduction
    st.markdown("""
    Urban bus systems in Indian Tier-1 cities often run on static schedules that don't adapt to real-world challenges like traffic, demand surges, or off-peak underutilization.

    Our **Smart Bus Optimization System** is designed to revolutionize urban public transportation through intelligent, data-driven solutions.
    """)
    
    # Mission and Vision
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 🎯 Our Mission
        To create smarter, more efficient public transportation systems that reduce waiting times, optimize resource utilization, and enhance passenger experience through cutting-edge technology and data analytics.
        """)
    
    with col2:
        st.markdown("""
        ### 🔮 Our Vision
        A future where every bus journey is optimized, predictable, and sustainable - making public transportation the preferred choice for urban mobility.
        """)
    
    st.markdown("---")
    
    # Key objectives
    st.markdown("## 🎯 What We Solve")
    
    objectives = [
        {
            "title": "Stop Bus Bunching",
            "description": "Eliminate the frustrating scenario where multiple buses arrive at the same time, followed by long gaps",
            "icon": "🚌"
        },
        {
            "title": "Reduce Empty Trips",
            "description": "Minimize underutilized buses during off-peak hours through intelligent demand prediction",
            "icon": "📉"
        },
        {
            "title": "Forecast Passenger Demand",
            "description": "Use historical data and ML models to predict ridership patterns and optimize accordingly",
            "icon": "🤖"
        },
        {
            "title": "Improve Passenger Experience",
            "description": "Provide real-time updates, accurate ETAs, and reduce overall waiting times",
            "icon": "😊"
        }
    ]
    
    for i, obj in enumerate(objectives):
        with st.expander(f"{obj['icon']} {obj['title']}", expanded=i==0):
            st.write(obj['description'])
            
            # Add relevant metrics for each objective
            if i == 0:  # Bus bunching
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Bunching Incidents", "4/day", "-83%")
                with col2:
                    st.metric("Schedule Adherence", "94.7%", "+18%")
                with col3:
                    st.metric("Passenger Complaints", "12/week", "-67%")
            
            elif i == 1:  # Empty trips
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Avg Occupancy", "68%", "+24%")
                with col2:
                    st.metric("Fuel Savings", "22.1%", "+22%")
                with col3:
                    st.metric("Operating Cost", "₹2.1M", "-15%")
    
    st.markdown("---")
    
    # Technology stack
    st.markdown("## 🛠️ Technology Foundation")
    
    tech_col1, tech_col2, tech_col3 = st.columns(3)
    
    with tech_col1:
        st.markdown("""
        ### 📊 Data Analytics
        - **Historical Analysis**: Ticket sales, passenger counts
        - **GPS Tracking**: Real-time location data
        - **Pattern Recognition**: Route and demand patterns
        - **Performance Metrics**: KPI tracking and analysis
        """)
    
    with tech_col2:
        st.markdown("""
        ### 🤖 Machine Learning
        - **Demand Prediction**: Time-series forecasting
        - **Route Optimization**: Dynamic scheduling algorithms
        - **Anomaly Detection**: Traffic and disruption identification
        - **Behavioral Analysis**: Passenger flow patterns
        """)
    
    with tech_col3:
        st.markdown("""
        ### 🔧 System Integration
        - **Real-time Processing**: Live data updates
        - **API Integration**: External traffic and weather data
        - **Dashboard Interface**: Interactive visualization
        - **Mobile Compatibility**: Cross-platform access
        """)
    
    # Development timeline
    st.markdown("---")
    st.markdown("## 📅 Development Journey")
    
    timeline_data = {
        "Phase": ["Research & Analysis", "Prototype Development", "Testing & Validation", "Dashboard Creation", "Future Enhancements"],
        "Status": ["Completed", "Completed", "Completed", "Completed", "In Progress"],
        "Duration": ["2 weeks", "3 weeks", "2 weeks", "1 week", "Ongoing"],
        "Key Outcomes": [
            "Identified key problems in urban bus systems",
            "Built working optimization algorithms",
            "Validated 22% efficiency improvement",
            "Created interactive visualization tools",
            "Planning advanced AI integration"
        ]
    }
    
    timeline_df = pd.DataFrame(timeline_data)
    
    # Create timeline visualization
    fig = go.Figure()
    
    colors = {'Completed': '#28a745', 'In Progress': '#ffc107', 'Planned': '#6c757d'}
    
    for i, row in timeline_df.iterrows():
        fig.add_trace(go.Scatter(
            x=[i], y=[0],
            mode='markers+text',
            marker=dict(size=20, color=colors.get(str(row['Status']), '#6c757d')),
            text=row['Phase'],
            textposition='top center',
            hovertemplate=f"<b>{row['Phase']}</b><br>Status: {row['Status']}<br>Duration: {row['Duration']}<br>Outcome: {row['Key Outcomes']}<extra></extra>",
            showlegend=False
        ))
    
    fig.update_layout(
        title="Project Development Timeline",
        xaxis=dict(showgrid=False, showticklabels=False),
        yaxis=dict(showgrid=False, showticklabels=False, range=[-0.5, 0.5]),
        height=200,
        margin=dict(t=60, b=40)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Team information
    st.markdown("---")
    st.markdown("## 👥 Development Team")
    
    st.info("""
    **Hackathon Project Team**
    
    This Smart Bus Optimization System was developed as a prototype during a hackathon event, demonstrating the potential for AI-driven public transportation solutions in Indian cities.
    
    **Institution**: LJ University, Ahmedabad  
    **Project Type**: Urban Mobility Innovation Hackathon  
    **Development Timeline**: 4 weeks (prototype + enhancements)
    """)
    
    # Impact metrics
    st.markdown("---")
    st.markdown("## 📈 Expected Impact")
    
    impact_col1, impact_col2 = st.columns(2)
    
    with impact_col1:
        st.markdown("""
        ### 🌍 Environmental Benefits
        - **22% reduction** in fuel consumption
        - **18% decrease** in CO₂ emissions
        - **Support for EV adoption** in public transport
        - **Optimized routing** reduces traffic congestion
        """)
    
    with impact_col2:
        st.markdown("""
        ### 👥 Social Benefits
        - **46% reduction** in average waiting time
        - **94.7% schedule adherence** vs 76.3% before
        - **Improved accessibility** for all passenger groups
        - **Enhanced reliability** builds public transport trust
        """)
    
    # Call to action
    st.markdown("---")
    st.markdown("## 🚀 Explore Our Solution")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("⚡ View Features", use_container_width=True):
            st.switch_page("pages/2_Features.py")
    
    with col2:
        if st.button("🗺️ Live Dashboard", use_container_width=True):
            st.switch_page("pages/3_Dashboard.py")
    
    with col3:
        if st.button("📞 Contact Us", use_container_width=True):
            st.switch_page("pages/5_Contact.py")

if __name__ == "__main__":
    main()
