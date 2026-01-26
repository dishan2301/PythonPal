import streamlit as st
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.website_analyzer import WebsiteAnalyzer
import json

# Page configuration
st.set_page_config(
    page_title="Website Explorer - PythonPal",
    page_icon="🔍",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 0.5rem;
        margin-bottom: 2rem;
    }
    .section-header {
        background: #f0f2f6;
        padding: 0.75rem 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    .detail-card {
        background: white;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e1e5e9;
        margin: 0.5rem 0;
    }
    .color-box {
        display: inline-block;
        width: 50px;
        height: 50px;
        margin: 5px;
        border: 1px solid #ccc;
        border-radius: 4px;
    }
    .metric-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

def display_metadata(metadata):
    """Display metadata section."""
    st.markdown('<div class="section-header"><h3>📄 Metadata & SEO</h3></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Title:**")
        st.info(metadata.get("title", "N/A"))
        
        st.write("**Description:**")
        st.info(metadata.get("description", "N/A") if metadata.get("description") else "No description found")
        
        st.write("**Keywords:**")
        st.info(metadata.get("keywords", "N/A") if metadata.get("keywords") else "No keywords found")
    
    with col2:
        st.write("**Author:**")
        st.info(metadata.get("author", "N/A") if metadata.get("author") else "Not specified")
        
        st.write("**Charset:**")
        st.info(metadata.get("charset", "N/A") if metadata.get("charset") else "Not specified")
        
        st.write("**Viewport:**")
        st.info(metadata.get("viewport", "N/A") if metadata.get("viewport") else "Not specified")
    
    # Open Graph tags
    if metadata.get("og_tags"):
        with st.expander("🔖 Open Graph Tags"):
            for key, value in metadata["og_tags"].items():
                st.write(f"**{key}:** {value}")
    
    # Twitter tags
    if metadata.get("twitter_tags"):
        with st.expander("🐦 Twitter Card Tags"):
            for key, value in metadata["twitter_tags"].items():
                st.write(f"**{key}:** {value}")

def display_colors(colors):
    """Display color scheme section."""
    st.markdown('<div class="section-header"><h3>🎨 Color Scheme</h3></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Top Hex Colors:**")
        if colors.get("hex_colors"):
            color_html = ""
            for color, count in colors["hex_colors"][:10]:
                color_html += f'<div style="display: flex; align-items: center; margin: 5px 0;">'
                color_html += f'<div class="color-box" style="background-color: {color};"></div>'
                color_html += f'<span style="margin-left: 10px;">{color} (used {count} times)</span>'
                color_html += '</div>'
            st.markdown(color_html, unsafe_allow_html=True)
        else:
            st.info("No hex colors found")
    
    with col2:
        st.write("**Top RGB Colors:**")
        if colors.get("rgb_colors"):
            for color, count in colors["rgb_colors"][:10]:
                st.write(f"• {color} (used {count} times)")
        else:
            st.info("No RGB colors found")

def display_fonts(fonts):
    """Display fonts section."""
    st.markdown('<div class="section-header"><h3>🔤 Typography</h3></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Font Families:**")
        if fonts.get("font_families"):
            for font, count in fonts["font_families"][:10]:
                st.write(f"• {font.strip()} (used {count} times)")
        else:
            st.info("No font families detected")
    
    with col2:
        st.write("**Google Fonts:**")
        if fonts.get("google_fonts"):
            for font_url in fonts["google_fonts"][:5]:
                st.write(f"• {font_url}")
        else:
            st.info("No Google Fonts detected")

def display_structure(structure):
    """Display structure section."""
    st.markdown('<div class="section-header"><h3>🏗️ Page Structure</h3></div>', unsafe_allow_html=True)
    
    # Structural elements count
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Sections", structure.get("sections", 0))
        st.metric("Articles", structure.get("articles", 0))
    
    with col2:
        st.metric("Navigation", structure.get("nav_elements", 0))
        st.metric("Forms", structure.get("forms", 0))
    
    with col3:
        st.metric("Tables", structure.get("tables", 0))
        st.metric("UL Lists", structure.get("lists", {}).get("ul", 0))
    
    with col4:
        st.metric("OL Lists", structure.get("lists", {}).get("ol", 0))
    
    # Headings
    st.write("**Heading Structure:**")
    headings = structure.get("headings", {})
    
    for level in ["h1", "h2", "h3", "h4", "h5", "h6"]:
        heading_list = headings.get(level, [])
        if heading_list:
            with st.expander(f"{level.upper()} Headings ({len(heading_list)})"):
                for i, heading in enumerate(heading_list[:10], 1):
                    st.write(f"{i}. {heading}")

def display_images(images):
    """Display images section."""
    st.markdown('<div class="section-header"><h3>🖼️ Images & Media</h3></div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Images", images.get("total_images", 0))
    
    with col2:
        st.metric("With Alt Text", images.get("images_with_alt", 0))
    
    with col3:
        st.metric("Without Alt", images.get("images_without_alt", 0))
    
    with col4:
        alt_percentage = 0
        if images.get("total_images", 0) > 0:
            alt_percentage = round((images.get("images_with_alt", 0) / images.get("total_images", 1)) * 100, 1)
        st.metric("Alt Text %", f"{alt_percentage}%")
    
    # Image formats
    if images.get("image_formats"):
        st.write("**Image Formats:**")
        format_html = ""
        for fmt, count in images["image_formats"].items():
            format_html += f"<span style='margin-right: 15px;'>• {fmt.upper()}: {count}</span>"
        st.markdown(format_html, unsafe_allow_html=True)
    
    # Sample images
    if images.get("sample_images"):
        with st.expander("📸 Sample Images"):
            for img in images["sample_images"][:5]:
                st.write(f"**URL:** {img['src']}")
                st.write(f"**Alt Text:** {img['alt']}")
                st.write(f"**Dimensions:** {img['width']} x {img['height']}")
                st.write("---")

def display_links(links):
    """Display links section."""
    st.markdown('<div class="section-header"><h3>🔗 Links & Navigation</h3></div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Links", links.get("total_links", 0))
    
    with col2:
        st.metric("Internal", links.get("internal_links", 0))
    
    with col3:
        st.metric("External", links.get("external_links", 0))
    
    with col4:
        st.metric("Email", links.get("email_links", 0))
    
    with col5:
        st.metric("Phone", links.get("tel_links", 0))
    
    col1, col2 = st.columns(2)
    
    with col1:
        if links.get("sample_internal"):
            with st.expander("📌 Sample Internal Links"):
                for link in links["sample_internal"][:10]:
                    st.write(f"**{link['text']}**")
                    st.caption(link['href'])
    
    with col2:
        if links.get("sample_external"):
            with st.expander("🌐 Sample External Links"):
                for link in links["sample_external"][:10]:
                    st.write(f"**{link['text']}**")
                    st.caption(link['href'])

def display_resources(resources):
    """Display scripts and styles section."""
    st.markdown('<div class="section-header"><h3>⚙️ Scripts & Stylesheets</h3></div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("External Scripts", resources.get("external_scripts", 0))
    
    with col2:
        st.metric("Internal Scripts", resources.get("internal_scripts", 0))
    
    with col3:
        st.metric("External Styles", resources.get("external_styles", 0))
    
    with col4:
        st.metric("Internal Styles", resources.get("internal_styles", 0))
    
    col1, col2 = st.columns(2)
    
    with col1:
        if resources.get("script_sources"):
            with st.expander("📜 Script Sources"):
                for src in resources["script_sources"][:10]:
                    st.caption(src)
    
    with col2:
        if resources.get("style_sources"):
            with st.expander("💅 Stylesheet Sources"):
                for src in resources["style_sources"][:10]:
                    st.caption(src)

def display_technologies(technologies):
    """Display detected technologies."""
    st.markdown('<div class="section-header"><h3>🛠️ Technology Stack</h3></div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**Frameworks:**")
        if technologies.get("frameworks"):
            for tech in technologies["frameworks"]:
                st.success(f"✓ {tech}")
        else:
            st.info("None detected")
    
    with col2:
        st.write("**CMS:**")
        if technologies.get("cms"):
            for tech in technologies["cms"]:
                st.success(f"✓ {tech}")
        else:
            st.info("None detected")
    
    with col3:
        st.write("**Analytics:**")
        if technologies.get("analytics"):
            for tech in technologies["analytics"]:
                st.success(f"✓ {tech}")
        else:
            st.info("None detected")

def display_performance(performance):
    """Display performance metrics."""
    st.markdown('<div class="section-header"><h3>⚡ Performance Metrics</h3></div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Page Size", f"{performance.get('page_size_kb', 0)} KB")
    
    with col2:
        st.metric("Response Time", f"{performance.get('response_time_ms', 0)} ms")
    
    with col3:
        st.metric("Status Code", performance.get('status_code', 0))
    
    with col4:
        st.metric("Compression", performance.get('compression', 'None'))

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🔍 Website Explorer</h1>
        <p>Analyze and explore website design, structure, and technical details</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Input form
    st.markdown("### Enter Website URL to Analyze")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        url = st.text_input(
            "Website URL",
            placeholder="https://example.com",
            help="Enter the complete URL including http:// or https://"
        )
    
    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        analyze_button = st.button("🔍 Analyze Website", use_container_width=True, type="primary")
    
    # Sample website suggestions
    st.markdown("**Try these sample websites:**")
    sample_col1, sample_col2, sample_col3, sample_col4 = st.columns(4)
    
    with sample_col1:
        if st.button("🌐 Example.com", use_container_width=True):
            st.session_state.sample_url = "https://example.com"
            st.rerun()
    
    with sample_col2:
        if st.button("🎨 Bootstrap", use_container_width=True):
            st.session_state.sample_url = "https://getbootstrap.com"
            st.rerun()
    
    with sample_col3:
        if st.button("📰 Wikipedia", use_container_width=True):
            st.session_state.sample_url = "https://en.wikipedia.org"
            st.rerun()
    
    with sample_col4:
        if st.button("🚀 GitHub", use_container_width=True):
            st.session_state.sample_url = "https://github.com"
            st.rerun()
    
    # Use sample URL if set
    if 'sample_url' in st.session_state and st.session_state.sample_url:
        url = st.session_state.sample_url
        st.session_state.sample_url = None
        analyze_button = True
    
    # Perform analysis
    if analyze_button and url:
        # Validate URL
        if not url.startswith(('http://', 'https://')):
            st.error("❌ Please enter a valid URL starting with http:// or https://")
            return
        
        # Show progress
        with st.spinner(f"🔍 Analyzing {url}... This may take a few seconds..."):
            try:
                # Create analyzer and perform analysis
                analyzer = WebsiteAnalyzer(url, timeout=15)
                results = analyzer.analyze_all()
                
                # Check for errors
                if "error" in results:
                    st.error(f"❌ Error: {results['error']}")
                    if "errors" in results:
                        for error in results["errors"]:
                            st.error(f"• {error}")
                    return
                
                # Display success message
                st.success(f"✅ Successfully analyzed {url}")
                
                st.markdown("---")
                
                # Display all sections
                display_metadata(results.get("metadata", {}))
                display_performance(results.get("performance", {}))
                display_colors(results.get("colors", {}))
                display_fonts(results.get("fonts", {}))
                display_structure(results.get("structure", {}))
                display_images(results.get("images", {}))
                display_links(results.get("links", {}))
                display_resources(results.get("resources", {}))
                display_technologies(results.get("technologies", {}))
                
                # Download option
                st.markdown("---")
                st.markdown("### 💾 Export Analysis")
                
                # Convert results to JSON
                json_str = json.dumps(results, indent=2)
                
                col1, col2, col3 = st.columns([1, 1, 2])
                
                with col1:
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_str,
                        file_name=f"website_analysis_{urlparse(url).netloc}.json",
                        mime="application/json",
                        use_container_width=True
                    )
                
                with col2:
                    if st.button("🔄 Analyze Another", use_container_width=True):
                        st.rerun()
                
            except Exception as e:
                st.error(f"❌ An unexpected error occurred: {str(e)}")
                st.exception(e)
    
    elif analyze_button:
        st.warning("⚠️ Please enter a URL to analyze")
    
    # Information section
    st.markdown("---")
    st.markdown("### ℹ️ About Website Explorer")
    
    with st.expander("What does this tool analyze?"):
        st.markdown("""
        The Website Explorer tool performs comprehensive analysis of any website, including:
        
        - **Metadata & SEO**: Page title, description, keywords, Open Graph tags
        - **Design Elements**: Color schemes, fonts, typography
        - **Structure**: Headings hierarchy, sections, forms, tables
        - **Images**: Count, alt text coverage, formats used
        - **Links**: Internal vs external links, email and phone links
        - **Resources**: Scripts and stylesheets (internal and external)
        - **Technologies**: Detected frameworks, CMS, analytics tools
        - **Performance**: Page size, response time, compression
        
        Perfect for:
        - 🎨 Design research and inspiration
        - 🔍 SEO and accessibility audits
        - 🛠️ Technology stack analysis
        - 📊 Competitive analysis
        """)
    
    with st.expander("How to use?"):
        st.markdown("""
        1. Enter the complete URL of the website you want to analyze (including http:// or https://)
        2. Click the "Analyze Website" button
        3. Wait for the analysis to complete (usually takes 5-15 seconds)
        4. Review the comprehensive analysis results
        5. Optionally download the results as JSON for future reference
        
        **Tips:**
        - Make sure the website is publicly accessible
        - Some websites may block automated analysis
        - Larger websites may take longer to analyze
        """)
    
    # Navigation
    st.markdown("---")
    st.markdown("### 🧭 Quick Navigation")
    
    nav_col1, nav_col2, nav_col3, nav_col4 = st.columns(4)
    
    with nav_col1:
        if st.button("🏠 Home", use_container_width=True):
            st.switch_page("app.py")
    
    with nav_col2:
        if st.button("📖 About", use_container_width=True):
            st.switch_page("pages/1_About.py")
    
    with nav_col3:
        if st.button("⚡ Features", use_container_width=True):
            st.switch_page("pages/2_Features.py")
    
    with nav_col4:
        if st.button("📬 Contact", use_container_width=True):
            st.switch_page("pages/5_Contact.py")

if __name__ == "__main__":
    main()
