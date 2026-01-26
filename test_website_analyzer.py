#!/usr/bin/env python3
"""
Test script for Website Analyzer
"""

from utils.website_analyzer import WebsiteAnalyzer
import json

def test_analyzer():
    """Test the website analyzer with example.com"""
    print("🔍 Testing Website Analyzer...")
    print("-" * 60)
    
    # Test with example.com
    url = "https://example.com"
    print(f"Analyzing: {url}")
    
    analyzer = WebsiteAnalyzer(url, timeout=10)
    results = analyzer.analyze_all()
    
    if "error" in results:
        print(f"❌ Error: {results['error']}")
        if "errors" in results:
            for error in results["errors"]:
                print(f"  • {error}")
        return False
    
    print("\n✅ Analysis completed successfully!")
    print("\n📊 Summary:")
    print(f"  • Title: {results['metadata'].get('title', 'N/A')}")
    print(f"  • Total Images: {results['images'].get('total_images', 0)}")
    print(f"  • Total Links: {results['links'].get('total_links', 0)}")
    print(f"  • Page Size: {results['performance'].get('page_size_kb', 0)} KB")
    print(f"  • Response Time: {results['performance'].get('response_time_ms', 0)} ms")
    
    # Show some colors if found
    if results['colors'].get('hex_colors'):
        print(f"\n🎨 Top Colors:")
        for color, count in results['colors']['hex_colors'][:5]:
            print(f"  • {color} (used {count} times)")
    
    # Show headings
    if results['structure'].get('headings', {}).get('h1'):
        print(f"\n📝 H1 Headings:")
        for h1 in results['structure']['headings']['h1'][:3]:
            print(f"  • {h1}")
    
    # Show detected technologies
    all_tech = []
    for category, techs in results['technologies'].items():
        all_tech.extend(techs)
    
    if all_tech:
        print(f"\n🛠️ Detected Technologies:")
        for tech in all_tech:
            print(f"  • {tech}")
    
    print("\n" + "-" * 60)
    print("✅ All tests passed!")
    
    return True

if __name__ == "__main__":
    success = test_analyzer()
    exit(0 if success else 1)
