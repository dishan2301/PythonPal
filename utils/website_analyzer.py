"""
Website Analyzer Utility
This module provides functions to analyze and extract details from websites.
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from collections import Counter
import json


class WebsiteAnalyzer:
    """Class to analyze website structure and design elements."""
    
    def __init__(self, url, timeout=10):
        """
        Initialize the website analyzer.
        
        Args:
            url (str): The URL of the website to analyze
            timeout (int): Request timeout in seconds
        """
        self.url = url
        self.timeout = timeout
        self.soup = None
        self.response = None
        self.errors = []
        
    def fetch_website(self):
        """
        Fetch the website content.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            self.response = requests.get(self.url, headers=headers, timeout=self.timeout)
            self.response.raise_for_status()
            self.soup = BeautifulSoup(self.response.content, 'lxml')
            return True
        except requests.exceptions.RequestException as e:
            self.errors.append(f"Error fetching website: {str(e)}")
            return False
        except Exception as e:
            self.errors.append(f"Unexpected error: {str(e)}")
            return False
    
    def extract_metadata(self):
        """
        Extract metadata from the website.
        
        Returns:
            dict: Dictionary containing metadata information
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        metadata = {
            "title": "",
            "description": "",
            "keywords": "",
            "author": "",
            "charset": "",
            "viewport": "",
            "og_tags": {},
            "twitter_tags": {}
        }
        
        # Title
        title_tag = self.soup.find('title')
        metadata["title"] = title_tag.string if title_tag else "No title found"
        
        # Meta tags
        meta_tags = self.soup.find_all('meta')
        for tag in meta_tags:
            name = tag.get('name', '').lower()
            property_val = tag.get('property', '').lower()
            content = tag.get('content', '')
            
            if name == 'description':
                metadata["description"] = content
            elif name == 'keywords':
                metadata["keywords"] = content
            elif name == 'author':
                metadata["author"] = content
            elif tag.get('charset'):
                metadata["charset"] = tag.get('charset')
            elif name == 'viewport':
                metadata["viewport"] = content
            elif property_val.startswith('og:'):
                metadata["og_tags"][property_val] = content
            elif name.startswith('twitter:'):
                metadata["twitter_tags"][name] = content
        
        return metadata
    
    def extract_colors(self):
        """
        Extract color scheme from inline styles and style tags.
        
        Returns:
            dict: Dictionary containing color information
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        colors = {
            "hex_colors": [],
            "rgb_colors": [],
            "color_keywords": []
        }
        
        # Extract from style tags
        style_tags = self.soup.find_all('style')
        for style in style_tags:
            text = style.string if style.string else ""
            # Find hex colors
            hex_colors = re.findall(r'#(?:[0-9a-fA-F]{3}){1,2}\b', text)
            colors["hex_colors"].extend(hex_colors)
            # Find rgb/rgba colors
            rgb_colors = re.findall(r'rgba?\([^)]+\)', text)
            colors["rgb_colors"].extend(rgb_colors)
        
        # Extract from inline styles
        elements_with_style = self.soup.find_all(style=True)
        for elem in elements_with_style:
            style = elem.get('style', '')
            hex_colors = re.findall(r'#(?:[0-9a-fA-F]{3}){1,2}\b', style)
            colors["hex_colors"].extend(hex_colors)
            rgb_colors = re.findall(r'rgba?\([^)]+\)', style)
            colors["rgb_colors"].extend(rgb_colors)
        
        # Count unique colors
        colors["hex_colors"] = list(Counter(colors["hex_colors"]).most_common(20))
        colors["rgb_colors"] = list(Counter(colors["rgb_colors"]).most_common(20))
        
        return colors
    
    def extract_fonts(self):
        """
        Extract font families used in the website.
        
        Returns:
            dict: Dictionary containing font information
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        fonts = {
            "font_families": [],
            "google_fonts": []
        }
        
        # Check for Google Fonts links
        google_font_links = self.soup.find_all('link', href=re.compile(r'fonts\.googleapis\.com'))
        for link in google_font_links:
            fonts["google_fonts"].append(link.get('href', ''))
        
        # Extract from style tags
        style_tags = self.soup.find_all('style')
        for style in style_tags:
            text = style.string if style.string else ""
            font_families = re.findall(r'font-family:\s*([^;]+)', text)
            fonts["font_families"].extend(font_families)
        
        # Extract from inline styles
        elements_with_style = self.soup.find_all(style=True)
        for elem in elements_with_style:
            style = elem.get('style', '')
            font_families = re.findall(r'font-family:\s*([^;]+)', style)
            fonts["font_families"].extend(font_families)
        
        # Count unique fonts
        fonts["font_families"] = list(Counter(fonts["font_families"]).most_common(15))
        
        return fonts
    
    def extract_structure(self):
        """
        Extract structural elements of the website.
        
        Returns:
            dict: Dictionary containing structure information
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        structure = {
            "headings": {
                "h1": [],
                "h2": [],
                "h3": [],
                "h4": [],
                "h5": [],
                "h6": []
            },
            "sections": 0,
            "articles": 0,
            "nav_elements": 0,
            "forms": 0,
            "tables": 0,
            "lists": {"ul": 0, "ol": 0}
        }
        
        # Extract headings
        for i in range(1, 7):
            headings = self.soup.find_all(f'h{i}')
            structure["headings"][f"h{i}"] = [h.get_text(strip=True)[:100] for h in headings[:10]]
        
        # Count structural elements
        structure["sections"] = len(self.soup.find_all('section'))
        structure["articles"] = len(self.soup.find_all('article'))
        structure["nav_elements"] = len(self.soup.find_all('nav'))
        structure["forms"] = len(self.soup.find_all('form'))
        structure["tables"] = len(self.soup.find_all('table'))
        structure["lists"]["ul"] = len(self.soup.find_all('ul'))
        structure["lists"]["ol"] = len(self.soup.find_all('ol'))
        
        return structure
    
    def extract_images(self):
        """
        Extract information about images on the website.
        
        Returns:
            dict: Dictionary containing image information
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        images_data = {
            "total_images": 0,
            "images_with_alt": 0,
            "images_without_alt": 0,
            "image_formats": {},
            "sample_images": []
        }
        
        images = self.soup.find_all('img')
        images_data["total_images"] = len(images)
        
        for img in images[:20]:  # Analyze first 20 images
            src = img.get('src', '')
            alt = img.get('alt', '')
            
            # Make absolute URL
            absolute_src = urljoin(self.url, src)
            
            # Check alt text
            if alt:
                images_data["images_with_alt"] += 1
            else:
                images_data["images_without_alt"] += 1
            
            # Detect format
            format_match = re.search(r'\.([a-zA-Z0-9]+)(?:\?|$)', absolute_src)
            if format_match:
                fmt = format_match.group(1).lower()
                images_data["image_formats"][fmt] = images_data["image_formats"].get(fmt, 0) + 1
            
            # Sample images
            if len(images_data["sample_images"]) < 10:
                images_data["sample_images"].append({
                    "src": absolute_src,
                    "alt": alt if alt else "No alt text",
                    "width": img.get('width', 'auto'),
                    "height": img.get('height', 'auto')
                })
        
        return images_data
    
    def extract_links(self):
        """
        Extract and categorize links from the website.
        
        Returns:
            dict: Dictionary containing link information
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        links_data = {
            "total_links": 0,
            "internal_links": 0,
            "external_links": 0,
            "email_links": 0,
            "tel_links": 0,
            "sample_internal": [],
            "sample_external": []
        }
        
        base_domain = urlparse(self.url).netloc
        links = self.soup.find_all('a', href=True)
        links_data["total_links"] = len(links)
        
        for link in links:
            href = link.get('href', '')
            
            if href.startswith('mailto:'):
                links_data["email_links"] += 1
            elif href.startswith('tel:'):
                links_data["tel_links"] += 1
            else:
                absolute_url = urljoin(self.url, href)
                link_domain = urlparse(absolute_url).netloc
                
                if link_domain == base_domain or not link_domain:
                    links_data["internal_links"] += 1
                    if len(links_data["sample_internal"]) < 10:
                        links_data["sample_internal"].append({
                            "text": link.get_text(strip=True)[:50],
                            "href": absolute_url
                        })
                else:
                    links_data["external_links"] += 1
                    if len(links_data["sample_external"]) < 10:
                        links_data["sample_external"].append({
                            "text": link.get_text(strip=True)[:50],
                            "href": absolute_url
                        })
        
        return links_data
    
    def extract_scripts_and_styles(self):
        """
        Extract information about scripts and stylesheets.
        
        Returns:
            dict: Dictionary containing script and style information
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        resources = {
            "internal_scripts": 0,
            "external_scripts": 0,
            "internal_styles": 0,
            "external_styles": 0,
            "script_sources": [],
            "style_sources": []
        }
        
        # Analyze scripts
        scripts = self.soup.find_all('script')
        for script in scripts:
            src = script.get('src')
            if src:
                resources["external_scripts"] += 1
                if len(resources["script_sources"]) < 15:
                    resources["script_sources"].append(urljoin(self.url, src))
            else:
                resources["internal_scripts"] += 1
        
        # Analyze stylesheets
        styles = self.soup.find_all('link', rel='stylesheet')
        for style in styles:
            href = style.get('href')
            if href:
                resources["external_styles"] += 1
                if len(resources["style_sources"]) < 15:
                    resources["style_sources"].append(urljoin(self.url, href))
        
        # Internal style tags
        internal_styles = self.soup.find_all('style')
        resources["internal_styles"] = len(internal_styles)
        
        return resources
    
    def extract_technology_stack(self):
        """
        Detect technologies and frameworks used.
        
        Returns:
            dict: Dictionary containing detected technologies
        """
        if not self.soup:
            return {"error": "Website not fetched"}
        
        technologies = {
            "frameworks": [],
            "libraries": [],
            "cms": [],
            "analytics": [],
            "other": []
        }
        
        # Check HTML content
        html_content = str(self.soup)
        
        # Common frameworks and libraries
        tech_patterns = {
            "frameworks": [
                ("React", r'react'),
                ("Vue.js", r'vue'),
                ("Angular", r'angular'),
                ("Bootstrap", r'bootstrap'),
                ("Tailwind", r'tailwind'),
                ("jQuery", r'jquery')
            ],
            "cms": [
                ("WordPress", r'wp-content|wp-includes'),
                ("Drupal", r'drupal'),
                ("Joomla", r'joomla')
            ],
            "analytics": [
                ("Google Analytics", r'google-analytics|gtag'),
                ("Google Tag Manager", r'googletagmanager'),
                ("Facebook Pixel", r'facebook.*pixel')
            ]
        }
        
        for category, patterns in tech_patterns.items():
            for tech_name, pattern in patterns:
                if re.search(pattern, html_content, re.IGNORECASE):
                    technologies[category].append(tech_name)
        
        return technologies
    
    def get_page_performance_info(self):
        """
        Get basic performance information.
        
        Returns:
            dict: Dictionary containing performance metrics
        """
        if not self.response:
            return {"error": "Website not fetched"}
        
        performance = {
            "page_size_kb": 0,
            "response_time_ms": 0,
            "status_code": 0,
            "compression": ""
        }
        
        # Page size
        if 'Content-Length' in self.response.headers:
            performance["page_size_kb"] = round(int(self.response.headers['Content-Length']) / 1024, 2)
        else:
            performance["page_size_kb"] = round(len(self.response.content) / 1024, 2)
        
        # Response time
        performance["response_time_ms"] = round(self.response.elapsed.total_seconds() * 1000, 2)
        
        # Status code
        performance["status_code"] = self.response.status_code
        
        # Compression
        performance["compression"] = self.response.headers.get('Content-Encoding', 'None')
        
        return performance
    
    def analyze_all(self):
        """
        Perform complete analysis of the website.
        
        Returns:
            dict: Dictionary containing all analysis results
        """
        if not self.fetch_website():
            return {"error": "Failed to fetch website", "errors": self.errors}
        
        analysis = {
            "url": self.url,
            "metadata": self.extract_metadata(),
            "colors": self.extract_colors(),
            "fonts": self.extract_fonts(),
            "structure": self.extract_structure(),
            "images": self.extract_images(),
            "links": self.extract_links(),
            "resources": self.extract_scripts_and_styles(),
            "technologies": self.extract_technology_stack(),
            "performance": self.get_page_performance_info()
        }
        
        return analysis
