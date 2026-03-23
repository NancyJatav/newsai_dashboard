# 📰 News Analytics Dashboard

**M.Tech Project - Advanced News Scraping and Analysis System**

A comprehensive web application for scraping, analyzing, and visualizing news articles from multiple sources with AI-powered sentiment analysis.

---

## 🌟 Features

### 1. **Multi-Source News Scraping**
- Google News RSS Feed
- BBC News
- Reuters
- Customizable search queries
- Batch scraping with rate limiting

### 2. **Advanced Analytics**
- **Sentiment Analysis**: VADER + BERT transformer models
- **Topic Modeling**: TF-IDF + K-Means clustering
- **Bias Detection**: Statistical analysis of sentiment extremity
- **Keyword Extraction**: Most frequent terms analysis
- **Source Comparison**: Cross-source analysis

### 3. **AI-Powered Insights**
- BERT (Bidirectional Encoder Representations from Transformers)
- Multiple model options: DistilBERT, RoBERTa, BERT
- Batch processing for efficiency
- Comparison with traditional methods

### 4. **Interactive Visualizations**
- Real-time dashboards with Plotly
- Source distribution charts
- Sentiment analysis graphs
- Topic clustering visualization
- Timeline analysis

### 5. **Data Management**
- SQLite database integration
- CSV export/import
- JSON report generation
- Session state management

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Internet connection (for scraping)

### Installation

1. **Clone or download the project**
```bash
cd news_analytics_project
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run setup script**
```bash
python setup.py
```

4. **Launch the dashboard**
```bash
streamlit run news_visualization_dashboard.py
```

5. **Open in browser**
The dashboard will automatically open at: `http://localhost:8501`

---

## 📁 Project Structure

```
news_analytics_project/
│
├── news_visualization_dashboard.py   # Main Streamlit dashboard
├── advanced_news_scraper.py          # Multi-source web scraper
├── news_analytics_engine.py          # Analysis algorithms
├── bert_sentiment_analyzer.py        # AI sentiment analysis
├── database_integration.py           # SQLite database manager
│
├── requirements.txt                  # Python dependencies
├── setup.py                          # Setup script
├── README.md                         # This file
│
└── sample_news_data.csv             # Sample data for testing
```

---

## 💻 Usage Guide

### 1. Scraping News

1. Navigate to **"🔍 Scrape News"** tab
2. Enter search query (e.g., "Artificial Intelligence")
3. Select news sources (Google News, BBC, Reuters)
4. Set max articles per source
5. Click **"🚀 START SCRAPING"**
6. Wait for scraping to complete
7. Download results as CSV

### 2. Analyzing Data

1. Go to **"📊 Analysis Dashboard"** tab
2. Data auto-loads if you just scraped
3. Or upload your own CSV file
4. View automatic analysis:
   - Key metrics
   - Sentiment distribution
   - Source comparison
   - Topic modeling
5. Filter and explore articles
6. Export analysis results

### 3. AI Sentiment Analysis

1. Navigate to **"🤖 AI Sentiment Analysis"** tab
2. Select BERT model variant:
   - **DistilBERT**: Fastest (recommended)
   - **RoBERTa**: Best for news/tweets
   - **BERT**: Multilingual support
3. Set batch size (16 recommended)
4. Click **"🚀 Run BERT Analysis"**
5. Compare with traditional sentiment
6. View detailed results

---

## 🎯 For M.Tech Presentation (Feb 14)

### Demo Preparation

#### **Option A: Live Demo**
1. Scrape real news before presentation
2. Have backup data ready (sample_news_data.csv)
3. Test all features beforehand
4. Prepare interesting search queries

#### **Option B: Offline Demo**
1. Use sample_news_data.csv
2. Pre-scrape data the day before
3. Save multiple analysis reports
4. Show pre-generated visualizations

### Key Points to Highlight

1. **Architecture**
   - Multi-tier design
   - Modular components
   - Scalable scraping

2. **Innovation**
   - BERT transformer integration
   - Real-time analysis
   - Multi-source aggregation

3. **Technical Stack**
   - Python + Streamlit
   - Beautiful visualizations with Plotly
   - Machine Learning with Scikit-learn
   - Deep Learning with Transformers

4. **Practical Applications**
   - Media monitoring
   - Brand sentiment tracking
   - Market research
   - Academic research

### Presentation Flow

```
1. Introduction (2 min)
   ↓
2. System Demo - Home Page (1 min)
   ↓
3. Live Scraping Demo (3 min)
   ↓
4. Analysis Dashboard (4 min)
   ↓
5. AI/BERT Analysis (3 min)
   ↓
6. Technical Architecture (2 min)
   ↓
7. Conclusion & Q&A (5 min)
```

---

## 🔧 Technical Details

### Data Flow

```
User Query → Scraper → Raw Data → Cleaning → 
Analysis Engine → Sentiment/Topics/Bias → 
Visualization → Dashboard Display
```

### Algorithms Used

1. **Sentiment Analysis**
   - VADER (Valence Aware Dictionary)
   - BERT Transformers (HuggingFace)

2. **Topic Modeling**
   - TF-IDF Vectorization
   - K-Means Clustering

3. **Bias Detection**
   - Sentiment extremity score
   - Herfindahl-Hirschman Index (HHI)

### Database Schema

```sql
articles (
    id, title, url, source, 
    published_date, content, summary, 
    category, scraped_at
)

sentiment_analysis (
    id, article_id, sentiment, 
    sentiment_score, confidence
)

entities (
    id, article_id, entity_type, 
    entity_text, confidence
)
```

---

## 📊 Sample Outputs

### Metrics
- Total articles analyzed
- Average sentiment score
- Positive/Negative/Neutral distribution
- Source diversity

### Visualizations
- Pie charts (source distribution)
- Bar charts (sentiment comparison)
- Histograms (score distribution)
- Scatter plots (bias analysis)
- Word clouds (keyword extraction)

---

## 🐛 Troubleshooting

### Common Issues

**Issue**: Module not found
```bash
Solution: pip install -r requirements.txt
```

**Issue**: Streamlit won't start
```bash
Solution: pip install --upgrade streamlit
```

**Issue**: No articles scraped
```bash
Solution 1: Check internet connection
Solution 2: Try different search query
Solution 3: Use sample_news_data.csv
```

**Issue**: BERT analysis too slow
```bash
Solution 1: Use DistilBERT model
Solution 2: Reduce batch size
Solution 3: Analyze fewer articles
```

**Issue**: Memory error
```bash
Solution: Reduce max articles per source
```

---

## 🔮 Future Enhancements

1. **Additional Sources**
   - CNN, The Guardian, AP News
   - Social media integration
   - RSS feed support

2. **Advanced Features**
   - Real-time monitoring
   - Alert system
   - Trend prediction
   - Named Entity Recognition (NER)

3. **Deployment**
   - Docker containerization
   - Cloud deployment (AWS/Azure)
   - API endpoints
   - Mobile app

4. **Collaboration**
   - Multi-user support
   - Shared dashboards
   - Comments/annotations
   - Export to PowerPoint

---

## 📚 Dependencies

### Core
- streamlit >= 1.31.0
- pandas >= 2.1.4
- numpy >= 1.26.3

### Visualization
- plotly >= 5.18.0
- matplotlib >= 3.8.0

### Scraping
- requests >= 2.31.0
- beautifulsoup4 >= 4.12.2
- feedparser >= 6.0.10

### Machine Learning
- scikit-learn >= 1.4.0
- transformers >= 4.38.0
- torch >= 2.0.0

### NLP
- nltk >= 3.8.1

---

## 👥 Credits

**Project**: News Analytics Dashboard  
**Type**: M.Tech Project  
**Year**: 2024-2025  
**Presentation Date**: February 14, 2026

**Technologies**:
- Python 3.8+
- Streamlit
- Plotly
- Scikit-learn
- BERT/Transformers
- NLTK

---

## 📄 License

This project is created for educational purposes (M.Tech project).

---

## 🎓 Academic Context

### Project Objectives
1. Develop automated news collection system
2. Implement sentiment analysis algorithms
3. Apply machine learning for topic detection
4. Create interactive visualization dashboard
5. Integrate state-of-the-art NLP models

### Learning Outcomes
- Web scraping techniques
- Natural language processing
- Machine learning applications
- Data visualization
- Full-stack development

---

## 📞 Support

For questions or issues:
1. Check this README
2. Review code comments
3. Test with sample data
4. Verify all dependencies installed

---

## ✅ Pre-Presentation Checklist

- [ ] All dependencies installed
- [ ] Sample data created
- [ ] Dashboard launches successfully
- [ ] Scraping functionality tested
- [ ] Analysis features working
- [ ] BERT model downloaded
- [ ] Visualizations rendering
- [ ] Export functions working
- [ ] Backup data prepared
- [ ] Presentation rehearsed

---

**Good luck with your presentation! 🚀**

For best results:
1. Practice the demo multiple times
2. Have backup data ready
3. Know your technical details
4. Prepare for questions about:
   - Architecture decisions
   - Algorithm choices
   - Scalability considerations
   - Real-world applications

**You've got this! 💪**