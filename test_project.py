"""
Test Script for News Analytics Dashboard
Run this to verify everything is working correctly!
"""
import sys
import os

def print_header(text):
    print("\n" + "="*70)
    print(text.center(70))
    print("="*70 + "\n")

def test_imports():
    """Test if all required modules can be imported"""
    print_header("🧪 TESTING IMPORTS")
    
    required_modules = {
        # Core
        'streamlit': 'Streamlit',
        'pandas': 'Pandas',
        'numpy': 'NumPy',
        
        # Visualization
        'plotly': 'Plotly',
        'matplotlib': 'Matplotlib',
        
        # Scraping
        'requests': 'Requests',
        'bs4': 'BeautifulSoup4',
        'feedparser': 'FeedParser',
        
        # ML
        'sklearn': 'Scikit-learn',
        'nltk': 'NLTK',
    }
    
    optional_modules = {
        'transformers': 'Transformers (for BERT)',
        'torch': 'PyTorch (for BERT)',
    }
    
    all_ok = True
    
    print("Required Modules:")
    for module, name in required_modules.items():
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - MISSING (REQUIRED)")
            all_ok = False
    
    print("\nOptional Modules (for AI features):")
    for module, name in optional_modules.items():
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ⚠️  {name} - Not installed (AI features will be limited)")
    
    return all_ok

def test_project_files():
    """Check if all project files exist"""
    print_header("📁 CHECKING PROJECT FILES")
    
    required_files = {
        'news_visualization_dashboard.py': 'Main Dashboard',
        'advanced_news_scraper.py': 'News Scraper',
        'news_analytics_engine.py': 'Analytics Engine',
        'bert_sentiment_analyzer.py': 'BERT Analyzer',
        'database_integration.py': 'Database Manager',
        'requirements.txt': 'Dependencies List',
        'sample_news_data.csv': 'Sample Data',
        'README.md': 'Documentation',
    }
    
    all_ok = True
    for filename, description in required_files.items():
        if os.path.exists(filename):
            print(f"  ✅ {filename} - {description}")
        else:
            print(f"  ❌ {filename} - MISSING")
            all_ok = False
    
    return all_ok

def test_scraper():
    """Test the news scraper"""
    print_header("🔍 TESTING NEWS SCRAPER")
    
    try:
        from advanced_news_scraper import AdvancedNewsScraper
        
        print("Creating scraper instance...")
        scraper = AdvancedNewsScraper()
        print("  ✅ Scraper initialized")
        
        print("\nTesting Google News scraping (limited test)...")
        articles = scraper.scrape_google_news("technology", max_articles=3)
        
        if articles and len(articles) > 0:
            print(f"  ✅ Successfully scraped {len(articles)} articles")
            print(f"  Sample title: {articles[0].title[:60]}...")
            return True
        else:
            print("  ⚠️  No articles scraped (might be network issue)")
            return False
            
    except Exception as e:
        print(f"  ❌ Scraper test failed: {str(e)}")
        return False

def test_analytics_engine():
    """Test the analytics engine"""
    print_header("📊 TESTING ANALYTICS ENGINE")
    
    try:
        import pandas as pd
        from news_analytics_engine import NewsAnalyticsEngine
        
        print("Loading sample data...")
        if not os.path.exists('sample_news_data.csv'):
            print("  ❌ sample_news_data.csv not found")
            return False
        
        df = pd.read_csv('sample_news_data.csv')
        print(f"  ✅ Loaded {len(df)} sample articles")
        
        print("\nInitializing analytics engine...")
        engine = NewsAnalyticsEngine(df)
        print("  ✅ Engine initialized")
        
        print("\nRunning sentiment analysis...")
        engine.analyze_sentiment()
        print("  ✅ Sentiment analysis complete")
        
        sentiment_counts = engine.df['sentiment'].value_counts()
        print(f"  Results: {sentiment_counts.to_dict()}")
        
        print("\nExtracting topics...")
        topics = engine.extract_topics(n_topics=3)
        if 'error' not in topics:
            print(f"  ✅ Found {len(topics)} topics")
        else:
            print(f"  ⚠️  Topic extraction issue: {topics.get('error')}")
        
        print("\nDetecting bias...")
        bias = engine.detect_bias()
        print(f"  ✅ Bias score: {bias.get('average_bias_proxy', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Analytics test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_bert_analyzer():
    """Test BERT sentiment analyzer"""
    print_header("🤖 TESTING BERT ANALYZER")
    
    try:
        from bert_sentiment_analyzer import BERTSentimentAnalyzer
        
        print("This test will download the BERT model if not cached.")
        print("This may take a few minutes the first time...")
        
        print("\nInitializing BERT analyzer (DistilBERT)...")
        analyzer = BERTSentimentAnalyzer(model_name='distilbert')
        
        if analyzer.is_loaded:
            print("  ✅ BERT model loaded successfully")
            
            print("\nTesting single text analysis...")
            result = analyzer.analyze_text("This is great news about technology!")
            print(f"  ✅ Result: {result['label']} (score: {result['score']})")
            
            return True
        else:
            print("  ❌ BERT model failed to load")
            return False
            
    except ImportError:
        print("  ⚠️  Transformers/PyTorch not installed")
        print("  Install with: pip install transformers torch")
        return False
    except Exception as e:
        print(f"  ❌ BERT test failed: {str(e)}")
        return False

def test_database():
    """Test database integration"""
    print_header("💾 TESTING DATABASE")
    
    try:
        from database_integration import NewsDatabase
        
        print("Creating test database...")
        db = NewsDatabase('test_news.db')
        print("  ✅ Database created")
        
        print("\nInserting test article...")
        article_data = {
            'title': 'Test Article',
            'url': 'https://test.com',
            'source': 'Test Source',
            'published_date': '2026-02-01',
            'content': 'Test content'
        }
        article_id = db.insert_article(article_data)
        print(f"  ✅ Article inserted (ID: {article_id})")
        
        print("\nGetting database stats...")
        stats = db.get_database_stats()
        print(f"  ✅ Stats: {stats}")
        
        db.close()
        
        # Cleanup
        if os.path.exists('test_news.db'):
            os.remove('test_news.db')
        
        return True
        
    except Exception as e:
        print(f"  ❌ Database test failed: {str(e)}")
        return False

def test_dashboard_launch():
    """Check if dashboard can be launched"""
    print_header("🚀 DASHBOARD LAUNCH CHECK")
    
    print("Testing if Streamlit can run...")
    try:
        import streamlit
        print(f"  ✅ Streamlit version: {streamlit.__version__}")
        print("\nTo launch dashboard, run:")
        print("  streamlit run news_visualization_dashboard.py")
        return True
    except ImportError:
        print("  ❌ Streamlit not installed")
        return False

def run_all_tests():
    """Run all tests"""
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║         🧪 NEWS ANALYTICS DASHBOARD - TEST SUITE                 ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    
    tests = [
        ("Import Test", test_imports),
        ("Project Files", test_project_files),
        ("News Scraper", test_scraper),
        ("Analytics Engine", test_analytics_engine),
        ("Database", test_database),
        ("Dashboard Launch", test_dashboard_launch),
        ("BERT Analyzer", test_bert_analyzer),  # Last as it's slowest
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n▶️  Running: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  ❌ Unexpected error: {str(e)}")
            results.append((test_name, False))
    
    # Print summary
    print_header("📋 TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\n{'='*70}")
    print(f"Results: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    print(f"{'='*70}\n")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Your project is ready!")
        print("\nNext steps:")
        print("  1. Run: streamlit run news_visualization_dashboard.py")
        print("  2. Test the dashboard manually")
        print("  3. Prepare your presentation")
    elif passed >= total * 0.8:
        print("✅ Most tests passed! Project is mostly ready.")
        print("\nReview failed tests and fix issues if needed.")
    else:
        print("⚠️  Several tests failed. Please review the errors above.")
        print("\nCommon fixes:")
        print("  • Run: pip install -r requirements.txt")
        print("  • Make sure all files are in the correct directory")
        print("  • Check internet connection for scraping tests")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Test suite error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)