# """
# Advanced News Scraper with Multi-Source Support
# Scrapes from: Google News, BBC, Reuters, The Guardian
# """
# import requests
# from bs4 import BeautifulSoup
# from datetime import datetime, timedelta
# import time
# import random
# import logging
# from typing import List, Dict, Optional
# from dataclasses import dataclass, asdict
# import pandas as pd
# from urllib.parse import quote_plus
# import feedparser

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)


# @dataclass
# class NewsArticle:
#     """Data structure for scraped news article"""
#     title: str
#     url: str
#     source: str
#     published_date: Optional[str]
#     summary: Optional[str]
#     content: Optional[str]
#     category: Optional[str]
#     scraped_at: str
    
#     def to_dict(self):
#         return asdict(self)


# class AdvancedNewsScraper:
#     """Multi-source news scraper"""
    
#     USER_AGENTS = [
#         'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
#         'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
#         'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
#     ]
    
#     def __init__(self):
#         self.articles = []
#         self.session = requests.Session()
        
#     def _get_headers(self):
#         """Get random headers to avoid blocking"""
#         return {
#             'User-Agent': random.choice(self.USER_AGENTS),
#             'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
#             'Accept-Language': 'en-US,en;q=0.9',
#         }
    
#     def _safe_request(self, url: str, timeout: int = 15) -> Optional[str]:
#         """Make a safe HTTP request with retries"""
#         for attempt in range(3):
#             try:
#                 time.sleep(random.uniform(1, 2))
#                 response = self.session.get(
#                     url,
#                     headers=self._get_headers(),
#                     timeout=timeout,
#                     allow_redirects=True
#                 )
#                 response.raise_for_status()
#                 return response.text
#             except Exception as e:
#                 logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
#                 if attempt == 2:
#                     return None
#                 time.sleep(2 ** attempt)
#         return None
    
#     def scrape_google_news(self, query: str, max_articles: int = 20) -> List[NewsArticle]:
#         """Scrape Google News RSS feed"""
#         logger.info(f"🔍 Scraping Google News for: {query}")
        
#         url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en"
        
#         try:
#             feed = feedparser.parse(url)
#             articles = []
            
#             for entry in feed.entries[:max_articles]:
#                 article = NewsArticle(
#                     title=entry.get('title', 'No Title'),
#                     url=entry.get('link', ''),
#                     source='Google News',
#                     published_date=entry.get('published', datetime.now().isoformat()),
#                     summary=entry.get('summary', ''),
#                     content=entry.get('description', ''),
#                     category='General',
#                     scraped_at=datetime.now().isoformat()
#                 )
#                 articles.append(article)
            
#             logger.info(f"✅ Scraped {len(articles)} articles from Google News")
#             return articles
#         except Exception as e:
#             logger.error(f"❌ Google News scraping failed: {str(e)}")
#             return []
    
#     def scrape_bbc_news(self, query: str, max_articles: int = 20) -> List[NewsArticle]:
#         """Scrape BBC News"""
#         logger.info(f"🔍 Scraping BBC News for: {query}")
        
#         search_url = f"https://www.bbc.com/search?q={quote_plus(query)}"
#         html = self._safe_request(search_url)
        
#         if not html:
#             return []
        
#         articles = []
#         soup = BeautifulSoup(html, 'html.parser')
        
#         # Find article links
#         article_links = soup.find_all('a', href=True, limit=max_articles)
        
#         for link in article_links[:max_articles]:
#             title = link.get_text(strip=True)
#             url = link.get('href', '')
            
#             if title and len(title) > 20 and 'bbc.com' in url:
#                 article = NewsArticle(
#                     title=title,
#                     url=url if url.startswith('http') else f"https://www.bbc.com{url}",
#                     source='BBC News',
#                     published_date=datetime.now().isoformat(),
#                     summary=title,
#                     content='',
#                     category='General',
#                     scraped_at=datetime.now().isoformat()
#                 )
#                 articles.append(article)
        
#         logger.info(f"✅ Scraped {len(articles)} articles from BBC News")
#         return articles
    
#     def scrape_reuters(self, query: str, max_articles: int = 20) -> List[NewsArticle]:
#         """Scrape Reuters"""
#         logger.info(f"🔍 Scraping Reuters for: {query}")
        
#         # Using Reuters RSS feed
#         url = f"https://www.reuters.com/rssfeed/businessNews"
        
#         try:
#             feed = feedparser.parse(url)
#             articles = []
            
#             for entry in feed.entries[:max_articles]:
#                 if query.lower() in entry.get('title', '').lower() or query.lower() in entry.get('summary', '').lower():
#                     article = NewsArticle(
#                         title=entry.get('title', 'No Title'),
#                         url=entry.get('link', ''),
#                         source='Reuters',
#                         published_date=entry.get('published', datetime.now().isoformat()),
#                         summary=entry.get('summary', ''),
#                         content='',
#                         category='Business',
#                         scraped_at=datetime.now().isoformat()
#                     )
#                     articles.append(article)
            
#             logger.info(f"✅ Scraped {len(articles)} articles from Reuters")
#             return articles
#         except Exception as e:
#             logger.error(f"❌ Reuters scraping failed: {str(e)}")
#             return []
    
#     def scrape_all_sources(
#         self,
#         query: str,
#         sources: List[str] = None,
#         max_per_source: int = 20
#     ) -> pd.DataFrame:
#         """Scrape from all selected sources"""
        
#         if sources is None:
#             sources = ['Google News', 'BBC News', 'Reuters']
        
#         all_articles = []
        
#         scraper_methods = {
#             'Google News': self.scrape_google_news,
#             'BBC News': self.scrape_bbc_news,
#             'Reuters': self.scrape_reuters,
#         }
        
#         for source in sources:
#             if source in scraper_methods:
#                 try:
#                     articles = scraper_methods[source](query, max_per_source)
#                     all_articles.extend(articles)
#                 except Exception as e:
#                     logger.error(f"Failed to scrape {source}: {str(e)}")
        
#         if not all_articles:
#             logger.warning("No articles scraped from any source")
#             return pd.DataFrame()
        
#         # Convert to DataFrame
#         df = pd.DataFrame([article.to_dict() for article in all_articles])
        
#         # Remove duplicates based on title
#         df = df.drop_duplicates(subset=['title'], keep='first')
        
#         logger.info(f"✅ Total articles scraped: {len(df)}")
        
#         return df
    
#     def save_to_csv(self, df: pd.DataFrame, filename: str = None):
#         """Save scraped data to CSV"""
#         if filename is None:
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             filename = f"scraped_news_{timestamp}.csv"
        
#         df.to_csv(filename, index=False, encoding='utf-8')
#         logger.info(f"💾 Saved to {filename}")
#         return filename


# # Quick test
# if __name__ == "__main__":
#     scraper = AdvancedNewsScraper()
#     df = scraper.scrape_all_sources("technology", max_per_source=5)
#     print(df.head())
"""
Advanced News Scraper with Multi-Source Support
Scrapes from: Google News, BBC, Reuters, The Guardian
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
import random
import logging
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import pandas as pd
from urllib.parse import quote_plus
import feedparser

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class NewsArticle:
    """Data structure for scraped news article"""
    title: str
    url: str
    source: str
    published_date: Optional[str]
    summary: Optional[str]
    content: Optional[str]
    category: Optional[str]
    scraped_at: str
    
    def to_dict(self):
        return asdict(self)


class AdvancedNewsScraper:
    """Multi-source news scraper"""
    
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
    ]
    
    def __init__(self):
        self.articles = []
        self.session = requests.Session()
        
    def _get_headers(self):
        """Get random headers to avoid blocking"""
        return {
            'User-Agent': random.choice(self.USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        }
    
    def _safe_request(self, url: str, timeout: int = 15) -> Optional[str]:
        """Make a safe HTTP request with retries"""
        for attempt in range(3):
            try:
                time.sleep(random.uniform(1, 2))
                response = self.session.get(
                    url,
                    headers=self._get_headers(),
                    timeout=timeout,
                    allow_redirects=True
                )
                response.raise_for_status()
                return response.text
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt == 2:
                    return None
                time.sleep(2 ** attempt)
        return None
    
    def scrape_google_news(self, query: str, max_articles: int = 20) -> List[NewsArticle]:
        """Scrape Google News RSS feed"""
        logger.info(f"🔍 Scraping Google News for: {query}")
        
        url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en"
        
        try:
            feed = feedparser.parse(url)
            articles = []
            
            for entry in feed.entries[:max_articles]:
                article = NewsArticle(
                    title=entry.get('title', 'No Title'),
                    url=entry.get('link', ''),
                    source='Google News',
                    published_date=entry.get('published', datetime.now().isoformat()),
                    summary=entry.get('summary', ''),
                    content=entry.get('description', ''),
                    category='General',
                    scraped_at=datetime.now().isoformat()
                )
                articles.append(article)
            
            logger.info(f"✅ Scraped {len(articles)} articles from Google News")
            return articles
        except Exception as e:
            logger.error(f"❌ Google News scraping failed: {str(e)}")
            return []
    
    def scrape_bbc_news(self, query: str, max_articles: int = 20) -> List[NewsArticle]:
        """Scrape BBC News via RSS feeds — BBC search page requires JS so we use RSS instead."""
        logger.info(f"🔍 Scraping BBC News for: {query}")

        # BBC public RSS feeds (reliable, no JS required)
        BBC_FEEDS = [
            "http://feeds.bbci.co.uk/news/rss.xml",
            "http://feeds.bbci.co.uk/news/world/rss.xml",
            "http://feeds.bbci.co.uk/news/technology/rss.xml",
            "http://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
            "http://feeds.bbci.co.uk/news/business/rss.xml",
            "http://feeds.bbci.co.uk/news/politics/rss.xml",
            "http://feeds.bbci.co.uk/news/health/rss.xml",
        ]

        articles = []
        query_lower = query.lower()
        query_words = set(query_lower.split())

        for feed_url in BBC_FEEDS:
            if len(articles) >= max_articles:
                break
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries:
                    if len(articles) >= max_articles:
                        break
                    title   = entry.get("title", "")
                    summary = entry.get("summary", "")
                    combined = (title + " " + summary).lower()

                    # Match if any query word appears in title or summary
                    if any(w in combined for w in query_words) or query_lower in combined:
                        article = NewsArticle(
                            title=title,
                            url=entry.get("link", ""),
                            source="BBC News",
                            published_date=entry.get("published", datetime.now().isoformat()),
                            summary=summary[:300] if summary else title,
                            content="",
                            category="General",
                            scraped_at=datetime.now().isoformat(),
                        )
                        articles.append(article)
            except Exception as e:
                logger.warning(f"BBC feed {feed_url} failed: {e}")
                continue

        # If no query-matched articles found, fall back to top headlines from first feed
        if not articles:
            logger.info("No query match in BBC feeds — returning top headlines as fallback")
            try:
                feed = feedparser.parse(BBC_FEEDS[0])
                for entry in feed.entries[:max_articles]:
                    articles.append(NewsArticle(
                        title=entry.get("title", "No Title"),
                        url=entry.get("link", ""),
                        source="BBC News",
                        published_date=entry.get("published", datetime.now().isoformat()),
                        summary=entry.get("summary", "")[:300],
                        content="",
                        category="General",
                        scraped_at=datetime.now().isoformat(),
                    ))
            except Exception as e:
                logger.error(f"BBC fallback failed: {e}")

        logger.info(f"✅ Scraped {len(articles)} articles from BBC News")
        return articles
    
    def scrape_reuters(self, query: str, max_articles: int = 20) -> List[NewsArticle]:
        """Scrape Reuters via multiple working RSS feeds.
        Note: reuters.com/rssfeed/* was discontinued in 2020.
        We use feeds.reuters.com and Google News filtered to Reuters as fallback.
        """
        logger.info(f"🔍 Scraping Reuters for: {query}")

        REUTERS_FEEDS = [
            "https://feeds.reuters.com/reuters/topNews",
            "https://feeds.reuters.com/reuters/worldNews",
            "https://feeds.reuters.com/reuters/businessNews",
            "https://feeds.reuters.com/reuters/technologyNews",
            "https://feeds.reuters.com/Reuters/domesticNews",
            "https://feeds.reuters.com/reuters/scienceNews",
        ]

        articles = []
        query_lower = query.lower()
        query_words = set(query_lower.split())

        for feed_url in REUTERS_FEEDS:
            if len(articles) >= max_articles:
                break
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries:
                    if len(articles) >= max_articles:
                        break
                    title   = entry.get("title", "")
                    summary = entry.get("summary", "")
                    combined = (title + " " + summary).lower()

                    if any(w in combined for w in query_words) or query_lower in combined:
                        article = NewsArticle(
                            title=title,
                            url=entry.get("link", ""),
                            source="Reuters",
                            published_date=entry.get("published", datetime.now().isoformat()),
                            summary=summary[:300] if summary else title,
                            content="",
                            category="Business",
                            scraped_at=datetime.now().isoformat(),
                        )
                        articles.append(article)
            except Exception as e:
                logger.warning(f"Reuters feed {feed_url} failed: {e}")
                continue

        # Fallback: use Google News filtered to reuters.com
        if not articles:
            logger.info("Reuters RSS gave 0 results — trying Google News filtered to reuters.com")
            try:
                gn_url = (
                    f"https://news.google.com/rss/search?"
                    f"q={quote_plus(query)}+site:reuters.com&hl=en-US&gl=US&ceid=US:en"
                )
                feed = feedparser.parse(gn_url)
                for entry in feed.entries[:max_articles]:
                    articles.append(NewsArticle(
                        title=entry.get("title", "No Title"),
                        url=entry.get("link", ""),
                        source="Reuters",
                        published_date=entry.get("published", datetime.now().isoformat()),
                        summary=entry.get("summary", "")[:300],
                        content="",
                        category="Business",
                        scraped_at=datetime.now().isoformat(),
                    ))
            except Exception as e:
                logger.error(f"Reuters Google News fallback failed: {e}")

        # Last resort: return top headlines from first working Reuters feed
        if not articles:
            logger.info("No query match — returning Reuters top headlines as fallback")
            try:
                feed = feedparser.parse(REUTERS_FEEDS[0])
                for entry in feed.entries[:max_articles]:
                    articles.append(NewsArticle(
                        title=entry.get("title", "No Title"),
                        url=entry.get("link", ""),
                        source="Reuters",
                        published_date=entry.get("published", datetime.now().isoformat()),
                        summary=entry.get("summary", "")[:300],
                        content="",
                        category="Business",
                        scraped_at=datetime.now().isoformat(),
                    ))
            except Exception as e:
                logger.error(f"Reuters final fallback failed: {e}")

        logger.info(f"✅ Scraped {len(articles)} articles from Reuters")
        return articles
    
    def scrape_all_sources(
        self,
        query: str,
        sources: List[str] = None,
        max_per_source: int = 20
    ) -> pd.DataFrame:
        """Scrape from all selected sources"""
        
        if sources is None:
            sources = ['Google News', 'BBC News', 'Reuters']
        
        all_articles = []
        
        scraper_methods = {
            'Google News': self.scrape_google_news,
            'BBC News': self.scrape_bbc_news,
            'Reuters': self.scrape_reuters,
        }
        
        for source in sources:
            if source in scraper_methods:
                try:
                    articles = scraper_methods[source](query, max_per_source)
                    all_articles.extend(articles)
                except Exception as e:
                    logger.error(f"Failed to scrape {source}: {str(e)}")
        
        if not all_articles:
            logger.warning("No articles scraped from any source")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame([article.to_dict() for article in all_articles])
        
        # Remove duplicates based on title
        df = df.drop_duplicates(subset=['title'], keep='first')
        
        logger.info(f"✅ Total articles scraped: {len(df)}")
        
        return df
    
    def save_to_csv(self, df: pd.DataFrame, filename: str = None):
        """Save scraped data to CSV"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scraped_news_{timestamp}.csv"
        
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"💾 Saved to {filename}")
        return filename


# Quick test
if __name__ == "__main__":
    scraper = AdvancedNewsScraper()
    df = scraper.scrape_all_sources("technology", max_per_source=5)
    print(df.head())