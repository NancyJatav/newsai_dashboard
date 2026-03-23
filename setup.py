"""
Quick Setup Script for News Analytics Dashboard
M.Tech Project Setup
"""
import subprocess
import sys
import os

def print_header(text):
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70 + "\n")

def install_dependencies():
    """Install all required packages"""
    print_header("📦 INSTALLING DEPENDENCIES")
    
    print("Installing core packages...")
    print("This may take a few minutes...\n")
    
    try:
        # Install from requirements.txt
        subprocess.check_call([
            sys.executable,
            "-m",
            "pip",
            "install",
            "-r",
            "requirements.txt",
            "--upgrade",
            "--quiet"
        ])
        
        print("\n✅ All dependencies installed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error installing dependencies: {e}")
        print("\nTry manually: pip install -r requirements.txt")
        return False

def download_nltk_data():
    """Download required NLTK data"""
    print_header("📚 DOWNLOADING NLTK DATA")
    
    try:
        import nltk
        print("Downloading NLTK packages...")
        nltk.download('vader_lexicon', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('punkt', quiet=True)
        print("✅ NLTK data downloaded!")
        return True
    except Exception as e:
        print(f"⚠️ NLTK download failed: {e}")
        return False

def test_imports():
    """Test if all modules can be imported"""
    print_header("🧪 TESTING INSTALLATION")
    
    modules_to_test = {
        'streamlit': 'Streamlit',
        'pandas': 'Pandas',
        'numpy': 'NumPy',
        'plotly': 'Plotly',
        'requests': 'Requests',
        'bs4': 'BeautifulSoup4',
        'sklearn': 'Scikit-learn',
        'nltk': 'NLTK'
    }
    
    all_ok = True
    for module, name in modules_to_test.items():
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - NOT INSTALLED")
            all_ok = False
    
    if all_ok:
        print("\n✅ All core modules working!")
    else:
        print("\n⚠️ Some modules missing. Run: pip install -r requirements.txt")
    
    return all_ok

def create_sample_data():
    """Create sample news data for testing"""
    print_header("📊 CREATING SAMPLE DATA")
    
    try:
        import pandas as pd
        from datetime import datetime, timedelta
        
        # Create realistic sample data
        sample_articles = []
        
        topics = [
            ("AI Revolution in Healthcare", "Google News", "Technology"),
            ("Climate Summit Reaches Agreement", "BBC News", "Environment"),
            ("New Space Mission Announced", "Reuters", "Science"),
            ("Economic Growth Predictions", "Google News", "Business"),
            ("Renewable Energy Breakthrough", "BBC News", "Technology"),
            ("Global Education Initiative", "Reuters", "Education"),
            ("Cybersecurity Threats Rising", "Google News", "Technology"),
            ("Medical Research Breakthrough", "BBC News", "Health"),
            ("Tech Giants Partnership", "Reuters", "Business"),
            ("Environmental Protection Measures", "Google News", "Environment"),
        ]
        
        for i, (title, source, category) in enumerate(topics):
            date = (datetime.now() - timedelta(days=i)).isoformat()
            sample_articles.append({
                'title': title,
                'url': f'https://example.com/article-{i}',
                'source': source,
                'published_date': date,
                'summary': f'Summary of {title.lower()}...',
                'content': f'Full content about {title.lower()}...',
                'category': category,
                'scraped_at': datetime.now().isoformat()
            })
        
        df = pd.DataFrame(sample_articles)
        df.to_csv('sample_news_data.csv', index=False)
        
        print(f"✅ Created sample_news_data.csv with {len(df)} articles")
        print("   Use this file to test the dashboard!")
        return True
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        return False

def print_instructions():
    """Print final instructions"""
    print_header("🎉 SETUP COMPLETE!")
    
    print("""
🚀 QUICK START GUIDE:

1️⃣  LAUNCH THE DASHBOARD:
   
   streamlit run news_visualization_dashboard.py
   
   The dashboard will open in your browser at: http://localhost:8501

2️⃣  TEST WITH SAMPLE DATA:
   
   • Click "📊 Analysis Dashboard"
   • Upload "sample_news_data.csv"
   • Explore the visualizations!

3️⃣  SCRAPE REAL NEWS:
   
   • Click "🔍 Scrape News"
   • Enter a search query (e.g., "Technology")
   • Select news sources
   • Click "🚀 START SCRAPING"

4️⃣  USE AI ANALYSIS:
   
   • After scraping, go to "🤖 AI Sentiment Analysis"
   • Select BERT model
   • Run advanced analysis

📚 PROJECT STRUCTURE:

news_analytics_project/
├── news_visualization_dashboard.py  ← Main dashboard
├── advanced_news_scraper.py         ← Web scraper
├── news_analytics_engine.py         ← Analysis engine
├── bert_sentiment_analyzer.py       ← AI sentiment
├── database_integration.py          ← Database support
├── requirements.txt                 ← Dependencies
├── setup.py                         ← This file
└── sample_news_data.csv            ← Test data

💡 TIPS FOR M.TECH PRESENTATION:

✓ Demonstrate live news scraping
✓ Show sentiment analysis visualizations
✓ Compare traditional vs BERT AI analysis
✓ Explain the architecture and data flow
✓ Highlight key features and innovations
✓ Prepare backup sample data in case of network issues

🆘 TROUBLESHOOTING:

Issue: Module not found
→ Solution: Run "pip install -r requirements.txt"

Issue: Streamlit won't start
→ Solution: Run "pip install --upgrade streamlit"

Issue: No articles scraped
→ Solution: Use sample_news_data.csv for demo

Issue: BERT analysis slow
→ Solution: Use smaller batch size or DistilBERT model

📞 NEED HELP?

• Check requirements.txt for dependencies
• Ensure Python 3.8+ is installed
• Test imports with: python -c "import streamlit; print('OK')"

✨ GOOD LUCK WITH YOUR PRESENTATION! ✨
""")

def main():
    """Main setup function"""
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║         📰 NEWS ANALYTICS DASHBOARD - SETUP 🚀                   ║
    ║                                                                  ║
    ║              M.Tech Project - Complete Setup                     ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    
    print("\n🎬 Starting setup process...\n")
    
    # Run setup steps
    steps = [
        ("Installing dependencies", install_dependencies),
        ("Downloading NLTK data", download_nltk_data),
        ("Testing installation", test_imports),
        ("Creating sample data", create_sample_data)
    ]
    
    results = []
    
    for step_name, step_func in steps:
        print(f"\n▶️  {step_name}...")
        result = step_func()
        results.append((step_name, result))
    
    # Print summary
    print_header("📋 SETUP SUMMARY")
    
    for step_name, result in results:
        status = "✅ SUCCESS" if result else "⚠️  WARNING"
        print(f"{status}: {step_name}")
    
    # Print final instructions
    print_instructions()
    
    print("\n🎊 Setup script finished!")
    print("💪 You're ready for your presentation!\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Setup error: {str(e)}")
        import traceback
        traceback.print_exc()