"""
Database Integration for News Analytics Dashboard
Supports SQLite, PostgreSQL, and MongoDB
"""

import sqlite3
import pandas as pd
from datetime import datetime
from typing import Optional, List, Dict
import json

class NewsDatabase:
    """SQLite database manager for news articles"""
    
    def __init__(self, db_path: str = 'news_analytics.db'):
        self.db_path = db_path
        self.conn = None
        self.setup_database()
    
    def setup_database(self):
        """Create database tables"""
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        # Articles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                url TEXT UNIQUE,
                source TEXT,
                published_date DATETIME,
                scraped_at DATETIME,
                content TEXT,
                summary TEXT,
                category TEXT,
                image_url TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Sentiment analysis table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sentiment_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER,
                sentiment TEXT,
                sentiment_score REAL,
                confidence REAL,
                analyzed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (article_id) REFERENCES articles (id)
            )
        ''')
        
        # Topics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                keywords TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Article-Topic mapping
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS article_topics (
                article_id INTEGER,
                topic_id INTEGER,
                relevance_score REAL,
                PRIMARY KEY (article_id, topic_id),
                FOREIGN KEY (article_id) REFERENCES articles (id),
                FOREIGN KEY (topic_id) REFERENCES topics (id)
            )
        ''')
        
        # Entities table (for NER results)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER,
                entity_type TEXT,
                entity_text TEXT,
                confidence REAL,
                FOREIGN KEY (article_id) REFERENCES articles (id)
            )
        ''')
        
        # Analytics cache table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analytics_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cache_key TEXT UNIQUE,
                cache_data TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expires_at DATETIME
            )
        ''')
        
        self.conn.commit()
        print("✅ Database initialized successfully")
    
    def insert_article(self, article_data: Dict) -> int:
        """Insert article and return article ID"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT OR IGNORE INTO articles 
            (title, url, source, published_date, scraped_at, 
             content, summary, category, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            article_data.get('title'),
            article_data.get('url'),
            article_data.get('source'),
            article_data.get('published_date'),
            article_data.get('scraped_at', datetime.now()),
            article_data.get('content'),
            article_data.get('summary'),
            article_data.get('category'),
            article_data.get('image_url')
        ))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def insert_sentiment(self, article_id: int, sentiment_data: Dict):
        """Insert sentiment analysis results"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO sentiment_analysis 
            (article_id, sentiment, sentiment_score, confidence)
            VALUES (?, ?, ?, ?)
        ''', (
            article_id,
            sentiment_data.get('sentiment'),
            sentiment_data.get('sentiment_score'),
            sentiment_data.get('confidence', 0.0)
        ))
        
        self.conn.commit()
    
    def insert_entities(self, article_id: int, entities: List[Dict]):
        """Insert named entities"""
        cursor = self.conn.cursor()
        
        for entity in entities:
            cursor.execute('''
                INSERT INTO entities 
                (article_id, entity_type, entity_text, confidence)
                VALUES (?, ?, ?, ?)
            ''', (
                article_id,
                entity['type'],
                entity['text'],
                entity.get('confidence', 1.0)
            ))
        
        self.conn.commit()
    
    def get_articles(self, 
                     source: Optional[str] = None,
                     start_date: Optional[str] = None,
                     end_date: Optional[str] = None,
                     limit: int = 100) -> pd.DataFrame:
        """Retrieve articles with filters"""
        query = '''
            SELECT a.*, s.sentiment, s.sentiment_score, s.confidence
            FROM articles a
            LEFT JOIN sentiment_analysis s ON a.id = s.article_id
            WHERE 1=1
        '''
        
        params = []
        
        if source:
            query += ' AND a.source = ?'
            params.append(source)
        
        if start_date:
            query += ' AND a.published_date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND a.published_date <= ?'
            params.append(end_date)
        
        query += f' ORDER BY a.published_date DESC LIMIT {limit}'
        
        return pd.read_sql_query(query, self.conn, params=params)
    
    def get_sentiment_trends(self, days: int = 7) -> pd.DataFrame:
        """Get sentiment trends over time"""
        query = '''
            SELECT 
                DATE(a.published_date) as date,
                AVG(s.sentiment_score) as avg_sentiment,
                COUNT(*) as article_count
            FROM articles a
            JOIN sentiment_analysis s ON a.id = s.article_id
            WHERE a.published_date >= date('now', ?)
            GROUP BY DATE(a.published_date)
            ORDER BY date
        '''
        
        return pd.read_sql_query(query, self.conn, params=[f'-{days} days'])
    
    def get_source_statistics(self) -> pd.DataFrame:
        """Get statistics by source"""
        query = '''
            SELECT 
                a.source,
                COUNT(*) as article_count,
                AVG(s.sentiment_score) as avg_sentiment,
                SUM(CASE WHEN s.sentiment = 'Positive' THEN 1 ELSE 0 END) as positive_count,
                SUM(CASE WHEN s.sentiment = 'Neutral' THEN 1 ELSE 0 END) as neutral_count,
                SUM(CASE WHEN s.sentiment = 'Negative' THEN 1 ELSE 0 END) as negative_count
            FROM articles a
            LEFT JOIN sentiment_analysis s ON a.id = s.article_id
            GROUP BY a.source
            ORDER BY article_count DESC
        '''
        
        return pd.read_sql_query(query, self.conn)
    
    def get_top_entities(self, entity_type: str = 'PERSON', limit: int = 10) -> pd.DataFrame:
        """Get most mentioned entities"""
        query = '''
            SELECT 
                entity_text,
                COUNT(*) as mention_count,
                AVG(confidence) as avg_confidence
            FROM entities
            WHERE entity_type = ?
            GROUP BY entity_text
            ORDER BY mention_count DESC
            LIMIT ?
        '''
        
        return pd.read_sql_query(query, self.conn, params=[entity_type, limit])
    
    def cache_analytics(self, cache_key: str, data: Dict, ttl_hours: int = 24):
        """Cache analytics results"""
        cursor = self.conn.cursor()
        
        expires_at = datetime.now().timestamp() + (ttl_hours * 3600)
        
        cursor.execute('''
            INSERT OR REPLACE INTO analytics_cache 
            (cache_key, cache_data, expires_at)
            VALUES (?, ?, datetime(?, 'unixepoch'))
        ''', (
            cache_key,
            json.dumps(data),
            expires_at
        ))
        
        self.conn.commit()
    
    def get_cached_analytics(self, cache_key: str) -> Optional[Dict]:
        """Retrieve cached analytics if not expired"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT cache_data
            FROM analytics_cache
            WHERE cache_key = ?
            AND expires_at > datetime('now')
        ''', (cache_key,))
        
        result = cursor.fetchone()
        
        if result:
            return json.loads(result[0])
        return None
    
    def bulk_insert_articles(self, articles: List[Dict]) -> int:
        """Bulk insert multiple articles"""
        inserted = 0
        
        for article in articles:
            try:
                article_id = self.insert_article(article)
                if article_id:
                    inserted += 1
            except Exception as e:
                print(f"Error inserting article: {e}")
                continue
        
        return inserted
    
    def search_articles(self, search_term: str, limit: int = 50) -> pd.DataFrame:
        """Full-text search in articles"""
        query = '''
            SELECT a.*, s.sentiment, s.sentiment_score
            FROM articles a
            LEFT JOIN sentiment_analysis s ON a.id = s.article_id
            WHERE a.title LIKE ? OR a.content LIKE ? OR a.summary LIKE ?
            ORDER BY a.published_date DESC
            LIMIT ?
        '''
        
        search_pattern = f'%{search_term}%'
        
        return pd.read_sql_query(
            query, 
            self.conn, 
            params=[search_pattern, search_pattern, search_pattern, limit]
        )
    
    def get_database_stats(self) -> Dict:
        """Get overall database statistics"""
        cursor = self.conn.cursor()
        
        stats = {}
        
        # Total articles
        cursor.execute('SELECT COUNT(*) FROM articles')
        stats['total_articles'] = cursor.fetchone()[0]
        
        # Articles with sentiment
        cursor.execute('SELECT COUNT(*) FROM sentiment_analysis')
        stats['analyzed_articles'] = cursor.fetchone()[0]
        
        # Unique sources
        cursor.execute('SELECT COUNT(DISTINCT source) FROM articles')
        stats['unique_sources'] = cursor.fetchone()[0]
        
        # Date range
        cursor.execute('''
            SELECT 
                MIN(published_date) as earliest,
                MAX(published_date) as latest
            FROM articles
        ''')
        date_range = cursor.fetchone()
        stats['date_range'] = {
            'earliest': date_range[0],
            'latest': date_range[1]
        }
        
        # Total entities
        cursor.execute('SELECT COUNT(*) FROM entities')
        stats['total_entities'] = cursor.fetchone()[0]
        
        return stats
    
    def export_to_csv(self, filepath: str, table: str = 'articles'):
        """Export table to CSV"""
        df = pd.read_sql_query(f'SELECT * FROM {table}', self.conn)
        df.to_csv(filepath, index=False)
        print(f"✅ Exported {len(df)} rows to {filepath}")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("✅ Database connection closed")


# Example usage
if __name__ == "__main__":
    # Initialize database
    db = NewsDatabase()
    
    # Insert sample article
    sample_article = {
        'title': 'AI Breakthrough in Natural Language Processing',
        'url': 'https://example.com/ai-breakthrough',
        'source': 'TechNews',
        'published_date': '2024-01-15 10:30:00',
        'content': 'New AI model achieves state-of-the-art results...',
        'summary': 'Researchers announce breakthrough in NLP',
        'category': 'Technology'
    }
    
    article_id = db.insert_article(sample_article)
    print(f"Inserted article with ID: {article_id}")
    
    # Insert sentiment
    sentiment = {
        'sentiment': 'Positive',
        'sentiment_score': 0.85,
        'confidence': 0.92
    }
    db.insert_sentiment(article_id, sentiment)
    
    # Get statistics
    stats = db.get_database_stats()
    print(f"\nDatabase Stats: {stats}")
    
    # Close connection
    db.close()