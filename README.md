# PythonPal - Smart Bus Optimization System

A comprehensive Streamlit-based web application designed to revolutionize urban public transportation through intelligent, data-driven solutions, with additional utility tools for developers.

## 🌟 Features

### Smart Bus System
- **Real-time Bus Tracking**: Monitor live bus locations and occupancy
- **Demand Prediction**: ML-based forecasting for ridership
- **Dynamic Rescheduling**: Optimize schedules to avoid bus bunching
- **Ticket Booking**: Complete booking and payment system
- **Analytics Dashboard**: Interactive visualizations and insights

### 🔍 Website Explorer (New!)
A powerful tool to analyze and explore any website's design, structure, and technical details.

**What it analyzes:**
- **Metadata & SEO**: Title, description, keywords, Open Graph tags, Twitter cards
- **Design Elements**: Color schemes (hex/RGB), font families, Google Fonts
- **Page Structure**: Headings hierarchy, sections, navigation, forms, tables
- **Images & Media**: Image count, alt text coverage, formats, sample images
- **Links**: Internal vs external links, email/phone links
- **Resources**: Scripts and stylesheets (internal and external sources)
- **Technology Stack**: Detected frameworks (React, Vue, Bootstrap), CMS, analytics
- **Performance**: Page size, response time, compression, HTTP status

**Perfect for:**
- 🎨 Design research and inspiration
- 🔍 SEO and accessibility audits
- 🛠️ Technology stack analysis
- 📊 Competitive analysis
- 🎓 Learning web development

## 🚀 Getting Started

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/dishan2301/PythonPal.git
cd PythonPal
```

2. Install dependencies:
```bash
pip install -r pyproject.toml
# or with uv:
uv sync
```

3. Run the application:
```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

## 📁 Project Structure

```
PythonPal/
├── app.py                          # Main application entry point
├── pages/                          # Streamlit pages
│   ├── 1_About.py                 # About page
│   ├── 2_Features.py              # Features showcase
│   ├── 3_Dashboard.py             # Live bus tracking dashboard
│   ├── 4_Future_Scope.py          # Future development plans
│   ├── 5_Contact.py               # Contact information
│   ├── 6_Book_Tickets.py          # Ticket booking system
│   ├── 7_Payment.py               # Payment processing
│   ├── 8_My_Bookings.py           # User bookings management
│   └── 9_Website_Explorer.py      # Website analysis tool
├── utils/                          # Utility modules
│   ├── bus_data.py                # Bus data generation
│   ├── database.py                # Database operations
│   ├── database_enhanced.py       # Enhanced database features
│   ├── visualization.py           # Data visualization tools
│   └── website_analyzer.py        # Website analysis engine
├── database_schema.sql             # PostgreSQL schema
├── pyproject.toml                  # Project dependencies
└── README.md                       # This file
```

## 🔧 Dependencies

### Core Framework
- **Streamlit**: Web application framework
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing
- **Plotly**: Interactive visualizations

### Database
- **PostgreSQL**: Primary database (via psycopg2-binary)

### Website Explorer
- **BeautifulSoup4**: HTML parsing
- **Requests**: HTTP requests
- **lxml**: Fast XML/HTML parsing

## 🎯 Usage

### Using the Website Explorer

1. Navigate to the **Website Explorer** page from the main menu
2. Enter a complete URL (including http:// or https://)
3. Click **"Analyze Website"** button
4. Wait for the analysis (typically 5-15 seconds)
5. Review the comprehensive results
6. Optionally download the analysis as JSON

**Example URLs to try:**
- https://example.com
- https://getbootstrap.com
- https://github.com
- Any publicly accessible website

### Using the Bus System

1. **Track Buses**: View live bus locations on the dashboard
2. **Book Tickets**: Select route, date, and passengers
3. **Manage Bookings**: View and manage your bookings
4. **View Analytics**: Explore system performance metrics

## 🛠️ Development

### Running Tests

```bash
# Test website analyzer
python test_website_analyzer.py

# Test database setup
python test_database.py

# Test booking workflow
python test_booking_workflow.py
```

### Database Setup

```bash
# Initialize database
python init_database.py

# Enhanced database with sample data
python init_database_enhanced.py
```

## 📊 Technology Stack

- **Frontend**: Streamlit, Plotly
- **Backend**: Python 3.11+
- **Database**: PostgreSQL
- **Web Scraping**: BeautifulSoup4, Requests
- **Data Processing**: Pandas, NumPy

## 🌐 API & Integration

The Website Explorer uses:
- **HTTP/HTTPS**: Standard web protocols
- **HTML Parsing**: BeautifulSoup4 with lxml parser
- **CSS Analysis**: Regex-based extraction
- **JavaScript Detection**: Pattern matching

## 🔒 Security & Privacy

- Website analysis is read-only and non-invasive
- No data is stored or shared with third parties
- Respects robots.txt and standard web practices
- User-Agent header clearly identifies the tool

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is part of a hackathon prototype and educational initiative.

## 👥 Authors

- **LJ University Team** - Initial work and bus optimization system
- **PythonPal Contributors** - Website Explorer and additional features

## 📧 Contact

- Email: smartbus@ljuniversity.edu.in
- Institution: LJ University, Ahmedabad

## 🙏 Acknowledgments

- Streamlit for the amazing web framework
- BeautifulSoup4 for HTML parsing capabilities
- Open source community for inspiration and tools

## 🚀 Future Enhancements

### Website Explorer
- [ ] Screenshot capture
- [ ] Mobile responsiveness analysis
- [ ] Lighthouse performance scoring
- [ ] Accessibility (WCAG) compliance checking
- [ ] Broken link detection
- [ ] Sitemap generation
- [ ] Advanced SEO recommendations

### Bus System
- [ ] AI-powered scheduling
- [ ] Mobile app integration
- [ ] IoT sensor integration
- [ ] Multi-city expansion
- [ ] Real-time traffic integration

---

Made with ❤️ by the PythonPal team
