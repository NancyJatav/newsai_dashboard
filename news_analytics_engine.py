"""
News Analytics Engine - Improved & more reliable version 2025
"""

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from collections import Counter
import re
import json
from datetime import datetime
import logging

# Optional but strongly recommended
try:
    import nltk
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    nltk.download('vader_lexicon', quiet=True)
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False
    print("Warning: NLTK + VADER not installed → using simple keyword fallback")

logger = logging.getLogger(__name__)

class NewsAnalyticsEngine:
    def __init__(self, df=None):
        self.df = df
        self.sia = None
        if VADER_AVAILABLE:
            self.sia = SentimentIntensityAnalyzer()

    def load_data(self, filepath: str):
        if filepath.endswith('.csv'):
            self.df = pd.read_csv(filepath)
        elif filepath.endswith('.json'):
            self.df = pd.read_json(filepath)
        else:
            raise ValueError("Only .csv and .json supported")
        
        # Basic cleaning
        for col in ['title', 'content', 'summary']:
            if col in self.df.columns:
                self.df[col] = self.df[col].fillna('').astype(str).str.strip()
        
        print(f"Loaded {len(self.df)} articles")

    def analyze_sentiment(self, text_column: str = 'title'):
        if self.df is None:
            raise ValueError("No data loaded")

        def simple_keyword_sentiment(text):
            text = str(text).lower()
            pos = len(re.findall(r'\b(good|great|excellent|breakthrough|success|win|positive)\b', text))
            neg = len(re.findall(r'\b(bad|terrible|crisis|fail|disaster|negative|warning)\b', text))
            if pos > neg: return 'Positive', 0.4
            if neg > pos: return 'Negative', -0.4
            return 'Neutral', 0.0

        def vader_sentiment(text):
            if not text.strip():
                return 'Neutral', 0.0
            scores = self.sia.polarity_scores(text)
            compound = scores['compound']
            if compound >= 0.05:    label = 'Positive'
            elif compound <= -0.05: label = 'Negative'
            else:                   label = 'Neutral'
            return label, round(compound, 3)

        if VADER_AVAILABLE:
            func = vader_sentiment
            print("Using VADER sentiment analysis")
        else:
            func = simple_keyword_sentiment
            print("VADER not available → using simple keyword fallback")

        self.df[['sentiment', 'sentiment_score']] = \
            self.df[text_column].apply(lambda x: pd.Series(func(x)))

    def extract_topics(self, n_topics: int = 5, text_column: str = 'title'):
        if len(self.df) < 3:
            return {"error": "Too few articles for topic modeling"}

        vectorizer = TfidfVectorizer(
            max_df=0.85, min_df=2,
            stop_words='english',
            ngram_range=(1,2),
            max_features=2000
        )

        try:
            X = vectorizer.fit_transform(self.df[text_column].fillna(''))
            if X.shape[1] == 0:
                return {"error": "No meaningful terms after TF-IDF"}

            actual_k = min(n_topics, X.shape[0] // 3 + 1, 8)
            kmeans = KMeans(n_clusters=actual_k, random_state=42, n_init=12)
            labels = kmeans.fit_predict(X)

            self.df['topic_cluster'] = labels.astype(str)

            topics = {}
            feature_names = vectorizer.get_feature_names_out()

            for i in range(actual_k):
                mask = (labels == i)
                if not mask.any(): continue

                center = kmeans.cluster_centers_[i]
                top_idx = center.argsort()[-15:][::-1]
                keywords = [feature_names[j] for j in top_idx if center[j] > 0.01]

                topics[f"Topic {i+1}"] = {
                    'keywords': keywords[:12],
                    'article_count': mask.sum(),
                    'sample_titles': self.df.loc[mask, 'title'].head(4).tolist()
                }

            return topics

        except Exception as e:
            logger.error(f"Topic modeling failed: {str(e)}")
            return {"error": str(e)}

    def detect_bias(self):
        if 'sentiment_score' not in self.df.columns:
            self.analyze_sentiment()

        # Extremity component
        extremity = self.df['sentiment_score'].abs().mean()

        # Source concentration (proxy for potential echo chamber)
        concentration = 1.0
        if 'source' in self.df.columns and len(self.df['source'].unique()) > 1:
            norm = self.df['source'].value_counts(normalize=True)
            concentration = (norm ** 2).sum()  # Herfindahl–Hirschman Index

        combined_bias_proxy = round((extremity + concentration) / 2, 3)

        self.df['bias_extremity'] = self.df['sentiment_score'].abs().round(3)
        self.df['bias_score'] = combined_bias_proxy   # document-level proxy

        return {
            "average_bias_proxy": combined_bias_proxy,
            "sentiment_extremity": round(extremity, 3),
            "source_concentration_hhi": round(concentration, 3)
        }

    def analyze_keywords(self, top_n: int = 30, text_column: str = 'title') -> dict:
        all_text = ' '.join(self.df[text_column].fillna('').astype(str))
        words = re.findall(r'\b[a-zA-Z]{3,}\b', all_text.lower())
        counter = Counter(words)
        return dict(counter.most_common(top_n))
    
    
    def analyze_sources(self) -> dict:
        """Basic source statistics - used by scrape_and_analyze.py"""
        if self.df is None or 'source' not in self.df.columns:
            return {
                'distribution': {},
                'avg_sentiment_score': {}
            }

        dist = self.df['source'].value_counts().to_dict()
        avg_sent = {}

        if 'sentiment_score' in self.df.columns:
            avg_sent = self.df.groupby('source')['sentiment_score'].mean().round(3).to_dict()

        return {
            'distribution': dist,
            'avg_sentiment_score': avg_sent
        }

    # ──────────────────────────────────────────────
    #   Report & Export
    # ──────────────────────────────────────────────

    def generate_full_report(self, filepath=None):
        if self.df is None or self.df.empty:
            return {}

        report = {
            "timestamp": datetime.now().isoformat(),
            "total_articles": len(self.df),
            "sources": self.df.get('source', pd.Series()).value_counts().to_dict(),
            "sentiment_distribution": self.df['sentiment'].value_counts().to_dict(),
            "avg_sentiment": float(self.df['sentiment_score'].mean().round(3)),
            "bias": self.detect_bias(),
            "keywords_top30": self.analyze_keywords(top_n=30)
        }

        if 'topic_cluster' in self.df.columns:
            report["topic_distribution"] = self.df['topic_cluster'].value_counts().to_dict()

        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"Report saved → {filepath}")

        return report
    
    def generate_insights(self) -> str:
        """Generate a human-readable summary / insights string
        Compatible with the original scrape_and_analyze.py
        """
        if self.df is None or self.df.empty:
            return "No data available for insights."

        total = len(self.df)
        sent_dist = self.df['sentiment'].value_counts().to_dict()
        avg_sent = round(self.df['sentiment_score'].mean(), 3)

        bias_info = self.detect_bias() if hasattr(self, 'detect_bias') else {}
        avg_bias = bias_info.get('average_bias_proxy', 'N/A')

        topics_count = len([c for c in self.df.columns if 'topic' in c.lower()])
        sources_count = self.df['source'].nunique() if 'source' in self.df.columns else 0

        lines = [
            f"📊 Analyzed {total} articles from {sources_count} different sources",
            f"Sentiment distribution: {sent_dist}",
            f"Average sentiment score: {avg_sent:.3f}",
            f"Average bias proxy score: {avg_bias}",
        ]

        if 'topic_cluster' in self.df.columns:
            topic_dist = self.df['topic_cluster'].value_counts().to_dict()
            lines.append(f"Identified {len(topic_dist)} main topics")
            lines.append(f"Topic distribution: {topic_dist}")

        lines.append("\nKey observations:")
        if avg_sent > 0.1:
            lines.append("→ Overall tone is mildly positive")
        elif avg_sent < -0.1:
            lines.append("→ Overall tone leans negative")
        else:
            lines.append("→ Mostly neutral tone")

        if isinstance(avg_bias, (int, float)) and avg_bias > 0.4:
            lines.append("⚠️  Moderate to high potential bias detected")
        elif isinstance(avg_bias, (int, float)) and avg_bias > 0.25:
            lines.append("ℹ️  Some signs of sentiment polarization")

        return "\n".join(lines)

    def export_analyzed_data(self, filepath=None):
        if self.df is None:
            raise ValueError("No data")

        if filepath is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = f"analyzed_news_{ts}.csv"

        self.df.to_csv(filepath, index=False, encoding='utf-8')
        print(f"Exported → {filepath}")
        return filepath