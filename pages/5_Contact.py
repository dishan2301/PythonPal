import streamlit as st
import pandas as pd
from datetime import datetime
import re

st.set_page_config(
    page_title="Contact - Smart Bus Optimization System", 
    page_icon="📬",
    layout="wide"
)

def validate_email(email):
    """Simple email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Simple phone validation"""
    pattern = r'^[\+]?[1-9][\d]{0,15}$'
    return re.match(pattern, phone.replace('-', '').replace(' ', '')) is not None

def main():
    st.title("📬 Contact Us")
    
    st.markdown("""
    Ready to transform your city's public transportation? Get in touch with our team to learn more about 
    implementing the Smart Bus Optimization System in your area.
    """)
    
    # Contact information section
    st.markdown("## 📍 Get In Touch")
    
    contact_col1, contact_col2, contact_col3 = st.columns(3)
    
    with contact_col1:
        st.markdown("""
        ### 🏢 **Headquarters**
        **LJ University**  
        LJ University Campus  
        Ahmedabad, Gujarat, India  
        Pin: 382210
        
        **📧 Email**  
        [smartbus@ljuniversity.edu.in](mailto:smartbus@ljuniversity.edu.in)
        
        **📞 Phone**  
        +91-98765-43210  
        +91-79-6777-8888
        """)
    
    with contact_col2:
        st.markdown("""
        ### ⏰ **Business Hours**
        **Monday - Friday**  
        9:00 AM - 6:00 PM IST
        
        **Saturday**  
        10:00 AM - 4:00 PM IST
        
        **Sunday**  
        Closed
        
        **🚨 Emergency Support**  
        24/7 for deployed systems
        """)
    
    with contact_col3:
        st.markdown("""
        ### 🌐 **Follow Us**
        
        **LinkedIn**  
        [Smart Bus Optimization](https://linkedin.com/company/smartbus)
        
        **Twitter**  
        [@SmartBusOpt](https://twitter.com/smartbusopt)
        
        **GitHub**  
        [github.com/smartbus](https://github.com/smartbus)
        
        **Instagram**  
        [@smartbus_tech](https://instagram.com/smartbus_tech)
        """)
    
    st.markdown("---")
    
    # Contact form
    st.markdown("## 📝 Send Us a Message")
    
    with st.form("contact_form"):
        form_col1, form_col2 = st.columns(2)
        
        with form_col1:
            name = st.text_input("👤 Full Name *", placeholder="Enter your full name")
            email = st.text_input("📧 Email Address *", placeholder="your.email@example.com")
            phone = st.text_input("📞 Phone Number", placeholder="+91-XXXXX-XXXXX")
        
        with form_col2:
            organization = st.text_input("🏢 Organization", placeholder="Your company/organization")
            position = st.text_input("💼 Position/Role", placeholder="Your job title")
            
            inquiry_type = st.selectbox(
                "📋 Inquiry Type *",
                [
                    "General Information",
                    "Partnership Opportunities", 
                    "Investment Discussion",
                    "Technical Demo Request",
                    "Implementation Proposal",
                    "Academic Collaboration",
                    "Media & Press",
                    "Support & Maintenance",
                    "Other"
                ]
            )
        
        # Full width fields
        subject = st.text_input("🏷️ Subject *", placeholder="Brief subject of your inquiry")
        
        message = st.text_area(
            "💬 Message *",
            placeholder="Please provide details about your inquiry, requirements, or questions...",
            height=150
        )
        
        # Additional options
        st.markdown("### Additional Information")
        
        additional_col1, additional_col2 = st.columns(2)
        
        with additional_col1:
            city = st.text_input("🏙️ City/Location", placeholder="Which city are you interested in?")
            timeline = st.selectbox(
                "⏱️ Implementation Timeline",
                ["Not specified", "Immediate (0-3 months)", "Short term (3-6 months)", 
                 "Medium term (6-12 months)", "Long term (12+ months)", "Research phase"]
            )
        
        with additional_col2:
            budget_range = st.selectbox(
                "💰 Budget Range (Optional)",
                ["Not specified", "< ₹10 Lakhs", "₹10-50 Lakhs", "₹50 Lakhs - 1 Crore", 
                 "₹1-5 Crores", "₹5+ Crores", "Seeking investment information"]
            )
            
            fleet_size = st.text_input("🚌 Bus Fleet Size", placeholder="Number of buses (if applicable)")
        
        # Newsletter subscription
        newsletter = st.checkbox("📰 Subscribe to our newsletter for updates and insights")
        
        # Terms and conditions
        terms_accepted = st.checkbox("✅ I agree to the terms and conditions and privacy policy *")
        
        # Submit button
        submitted = st.form_submit_button("🚀 Send Message", use_container_width=True)
        
        if submitted:
            # Validation
            errors = []
            
            if not name.strip():
                errors.append("Name is required")
            if not email.strip():
                errors.append("Email is required")
            elif not validate_email(email):
                errors.append("Please enter a valid email address")
            if phone and not validate_phone(phone):
                errors.append("Please enter a valid phone number")
            if not subject.strip():
                errors.append("Subject is required")
            if not message.strip():
                errors.append("Message is required")
            if not terms_accepted:
                errors.append("Please accept the terms and conditions")
            
            if errors:
                st.error("Please fix the following errors:")
                for error in errors:
                    st.error(f"• {error}")
            else:
                # Success message (in real application, this would send email)
                st.success("✅ Thank you for your message! We'll get back to you within 24 hours.")
                
                # Show submitted information (for demonstration)
                with st.expander("📋 Message Summary", expanded=True):
                    st.markdown(f"""
                    **Contact Details:**
                    - **Name:** {name}
                    - **Email:** {email}
                    - **Phone:** {phone if phone else 'Not provided'}
                    - **Organization:** {organization if organization else 'Not provided'}
                    - **Position:** {position if position else 'Not provided'}
                    
                    **Inquiry Details:**
                    - **Type:** {inquiry_type}
                    - **Subject:** {subject}
                    - **Message:** {message}
                    
                    **Additional Information:**
                    - **City:** {city if city else 'Not specified'}
                    - **Timeline:** {timeline}
                    - **Budget Range:** {budget_range}
                    - **Fleet Size:** {fleet_size if fleet_size else 'Not specified'}
                    - **Newsletter:** {'Yes' if newsletter else 'No'}
                    
                    **Submitted:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                    """)
                
                st.info("📧 A confirmation email has been sent to your email address.")
    
    st.markdown("---")
    
    # FAQ Section
    st.markdown("## ❓ Frequently Asked Questions")
    
    faqs = [
        {
            "question": "What cities can implement this system?",
            "answer": "Our system is designed for Indian Tier-1 and Tier-2 cities with bus fleets of 50+ vehicles. We can adapt the solution for cities with different scales and requirements."
        },
        {
            "question": "What's the typical implementation timeline?", 
            "answer": "Implementation typically takes 3-6 months for a pilot program and 6-12 months for full city-wide deployment, depending on fleet size and integration requirements."
        },
        {
            "question": "Do you provide training and support?",
            "answer": "Yes, we provide comprehensive training for operators, ongoing technical support, and regular system updates. Our team offers 24/7 support for critical issues."
        },
        {
            "question": "Can the system integrate with existing infrastructure?",
            "answer": "Absolutely. Our system is designed to work with existing GPS systems, ticketing platforms, and traffic management systems. We ensure seamless integration."
        },
        {
            "question": "What's the return on investment (ROI)?",
            "answer": "Most implementations see 15-25% cost savings within the first year through fuel efficiency, reduced maintenance, and improved passenger satisfaction."
        },
        {
            "question": "Is there a mobile app for passengers?",
            "answer": "The mobile app is currently in development as part of our Phase 4 roadmap, expected in Q1-Q2 2025. The current system provides web-based passenger information."
        }
    ]
    
    for i, faq in enumerate(faqs):
        with st.expander(f"Q{i+1}: {faq['question']}", expanded=i==0):
            st.write(faq['answer'])
    
    st.markdown("---")
    
    # Team information
    st.markdown("## 👥 Our Team")
    
    st.markdown("""
    Our Smart Bus Optimization System is developed by a dedicated team of engineers, data scientists, 
    and urban mobility experts from LJ University, Ahmedabad.
    
    **Key Team Members:**
    - **Project Lead**: Transportation Systems Engineering
    - **AI/ML Team**: Machine Learning and Data Analytics
    - **Software Development**: Full-stack and mobile development
    - **Urban Planning Consultants**: Traffic and mobility experts
    - **Business Development**: Partnership and deployment specialists
    """)
    
    # Location map (placeholder)
    st.markdown("---")
    st.markdown("## 🗺️ Find Us")
    
    # Create a simple map representation (in a real app, you'd use actual map integration)
    map_col1, map_col2 = st.columns([2, 1])
    
    with map_col1:
        st.info("""
        **LJ University Campus**  
        📍 Sarkhej-Gandhinagar Highway, Near Sola-Sindhu Bus Stand, Ahmedabad, Gujarat 382210
        
        **Getting Here:**
        - 🚌 **By Bus**: Direct BRTS connectivity to Sola Science City
        - 🚗 **By Car**: Ample parking available on campus
        - 🚇 **By Metro**: Sola Bhavan Road Metro Station (2 km)
        - ✈️ **Airport**: 25 minutes from Ahmedabad Airport
        """)
    
    with map_col2:
        st.markdown("""
        **Campus Facilities:**
        - 🖥️ Advanced Computing Labs
        - 🤖 AI Research Center  
        - 🚌 Transportation Research Lab
        - ☕ Meeting Rooms & Cafeteria
        - 🅿️ Visitor Parking
        """)
    
    # Quick contact buttons
    st.markdown("---")
    st.markdown("## 🚀 Quick Actions")
    
    quick_col1, quick_col2, quick_col3, quick_col4 = st.columns(4)
    
    with quick_col1:
        if st.button("📧 Send Email", use_container_width=True):
            st.markdown("**Email us at:** smartbus@ljuniversity.edu.in")
    
    with quick_col2:
        if st.button("📞 Call Now", use_container_width=True):
            st.markdown("**Call us at:** +91-98765-43210")
    
    with quick_col3:
        if st.button("🗺️ View Demo", use_container_width=True):
            st.switch_page("pages/3_Dashboard.py")
    
    with quick_col4:
        if st.button("🏠 Back Home", use_container_width=True):
            st.switch_page("app.py")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
    <p>Smart Bus Optimization System | LJ University, Ahmedabad | 
    Email: smartbus@ljuniversity.edu.in | Phone: +91-98765-43210</p>
    <p>© 2024 Smart Bus Optimization System. All rights reserved.</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
