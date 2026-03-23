"""
AI-Powered Multi-Source Content Analytics Dashboard - Dark Theme
M.Tech Project
Pages: Home | Scrape News | Analysis Dashboard | AI Sentiment | Compare Datasets | Activity Log | Admin Panel
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
from datetime import datetime
from collections import Counter
import re
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# ── Optional imports ─────────────────────────────────────────────────────────
AUTH_AVAILABLE      = False
SCRAPER_AVAILABLE   = False
ANALYTICS_AVAILABLE = False
BERT_AVAILABLE      = False
WORDCLOUD_AVAILABLE = False

try:
    from auth_system import AuthenticationManager, ActivityLogger
    AUTH_AVAILABLE = True
except ImportError:
    pass

try:
    from advanced_news_scraper import AdvancedNewsScraper
    SCRAPER_AVAILABLE = True
except ImportError:
    pass

try:
    from news_analytics_engine import NewsAnalyticsEngine
    ANALYTICS_AVAILABLE = True
except ImportError:
    pass

try:
    from bert_sentiment_analyzer import BERTSentimentAnalyzer
    BERT_AVAILABLE = True
except ImportError:
    pass

try:
    from wordcloud import WordCloud
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    WORDCLOUD_AVAILABLE = True
except ImportError:
    pass

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI-Powered Multi-Source Content Analytics Dashboard",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

* { font-family: 'DM Sans', sans-serif; }
h1,h2,h3,h4 { font-family: 'Syne', sans-serif; }

.stApp { background:#0d0f14; color:#e8eaf0; }

section[data-testid="stSidebar"] { background:#13151c !important; border-right:1px solid #1e2130; }
section[data-testid="stSidebar"] * { color:#c8ccd8 !important; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color:#ffffff !important; }

.main-header {
    background:linear-gradient(135deg,#1a1d2e 0%,#16192a 100%);
    border:1px solid #2a2d3e; padding:2rem 2.5rem; border-radius:16px;
    margin-bottom:2rem; position:relative; overflow:hidden;
}
.main-header::before {
    content:''; position:absolute; top:-60px; right:-60px;
    width:200px; height:200px;
    background:radial-gradient(circle,rgba(99,102,241,0.15) 0%,transparent 70%);
    border-radius:50%;
}
.main-header h1 { color:#ffffff; margin:0; font-size:1.9rem; font-weight:800; }
.main-header p  { color:#8b8fa8; margin:0.4rem 0 0 0; font-size:0.95rem; }

.metric-card {
    background:#13151c; border:1px solid #1e2130; border-radius:14px;
    padding:1.4rem 1.6rem; transition:border-color 0.2s,transform 0.2s; margin:0.4rem 0;
}
.metric-card:hover { border-color:#6366f1; transform:translateY(-2px); }
.metric-card h4 {
    color:#6b7080; font-size:0.78rem; text-transform:uppercase;
    letter-spacing:0.08em; margin:0 0 4px 0;
}
.metric-card h2 { margin:0; font-family:'Syne',sans-serif; }

.article-card {
    background:#13151c; border:1px solid #1e2130;
    border-left:3px solid #6366f1; border-radius:12px;
    padding:1.2rem 1.4rem; margin:0.7rem 0; transition:border-color 0.2s;
}
.article-card:hover { border-left-color:#818cf8; }
.article-card h4 { color:#e8eaf0; margin:0 0 0.5rem 0; font-size:0.95rem; line-height:1.4; }
.article-card p  { color:#8b8fa8; font-size:0.82rem; margin:4px 0; }
.article-card a  { color:#818cf8; font-size:0.8rem; text-decoration:none; }
.article-card a:hover { color:#a5b4fc; }

.stButton > button {
    background:linear-gradient(135deg,#6366f1,#818cf8); color:white;
    border:none; border-radius:10px; font-weight:600;
    padding:0.6rem 1.6rem; width:100%; transition:opacity 0.2s,transform 0.1s;
}
.stButton > button:hover { opacity:0.9; transform:translateY(-1px); }

.login-box {
    background:#13151c; border:1px solid #1e2130;
    border-radius:20px; padding:2.5rem; max-width:440px; margin:3rem auto;
}

.user-info {
    background:linear-gradient(135deg,#1e2235,#1a1d2e);
    border:1px solid #2a2d3e; border-radius:12px;
    padding:1rem 1.2rem; margin-bottom:1.2rem;
}
.user-info h3 { color:#ffffff !important; margin:0 0 4px 0; font-size:1rem; }
.user-info p  { color:#8b8fa8 !important; font-size:0.78rem; margin:2px 0; }

.stTabs [data-baseweb="tab-list"] { gap:8px; background:transparent; }
.stTabs [data-baseweb="tab"] {
    background:#13151c; border:1px solid #1e2130;
    border-radius:10px; color:#8b8fa8 !important; padding:6px 16px;
}
.stTabs [aria-selected="true"] {
    background:#1e2235 !important; border-color:#6366f1 !important;
    color:#c7d2fe !important;
}

div[data-testid="stMetricValue"] { color:#ffffff !important; }
div[data-testid="stMetricLabel"] { color:#8b8fa8 !important; }

/* Compare page */
.ds-header-a {
    background:linear-gradient(135deg,#6366f1,#818cf8);
    color:white; padding:0.9rem 1.2rem; border-radius:12px;
    font-weight:700; font-size:1rem; text-align:center;
    margin-bottom:0.8rem; font-family:'Syne',sans-serif;
}
.ds-header-b {
    background:linear-gradient(135deg,#f093fb,#f5576c);
    color:white; padding:0.9rem 1.2rem; border-radius:12px;
    font-weight:700; font-size:1rem; text-align:center;
    margin-bottom:0.8rem; font-family:'Syne',sans-serif;
}
.cmp-metric {
    background:#13151c; border:1px solid #1e2130;
    border-radius:12px; padding:1rem 1.2rem;
    text-align:center; margin-bottom:0.5rem;
}
.cmp-label { font-size:0.72rem; color:#6b7080; text-transform:uppercase; letter-spacing:0.07em; }
.cmp-value { font-size:1.5rem; font-weight:700; margin-top:3px; font-family:'Syne',sans-serif; }
.winner {
    display:inline-block;
    background:linear-gradient(135deg,#f6d365,#fda085);
    color:white; font-size:0.68rem; font-weight:700;
    padding:1px 8px; border-radius:20px; margin-left:6px; vertical-align:middle;
}
.insight-cmp {
    background:#13151c; border:1px solid #1e2130;
    border-left:3px solid #6366f1; border-radius:0 12px 12px 0;
    padding:0.8rem 1.1rem; margin:0.4rem 0;
    font-size:0.87rem; color:#d4d8e8; line-height:1.6;
}
.insight-cmp-b { border-left-color:#f5576c; }

/* Activity Log */
.log-wrap { background:#13151c; border:1px solid #1e2130; border-radius:12px; padding:0.4rem 0; }
.log-row {
    display:flex; align-items:center; gap:12px;
    padding:0.6rem 1rem; border-bottom:1px solid #1a1d2c; font-size:0.83rem;
}
.log-row:last-child { border-bottom:none; }
.log-time     { color:#6b7080; min-width:135px; font-family:monospace; font-size:0.76rem; }
.log-user     { color:#818cf8; min-width:75px; font-weight:600; }
.log-activity { font-weight:600; min-width:110px; }
.log-detail   { color:#8b8fa8; font-size:0.78rem; margin-left:auto; }

/* Admin panel */
.admin-user-card {
    background:#13151c; border:1px solid #1e2130;
    border-radius:12px; padding:1rem 1.2rem; margin:0.5rem 0;
}
.role-badge {
    display:inline-block; font-size:0.68rem; font-weight:700;
    padding:2px 8px; border-radius:20px; margin-left:6px;
}
.role-admin { background:rgba(245,158,11,0.2); color:#f59e0b; }
.role-user  { background:rgba(99,102,241,0.2); color:#818cf8; }
</style>
""", unsafe_allow_html=True)

# ── Auth setup ────────────────────────────────────────────────────────────────
if AUTH_AVAILABLE:
    @st.cache_resource
    def get_auth_manager():
        return AuthenticationManager()

    @st.cache_resource
    def get_activity_logger():
        return ActivityLogger()

    auth   = get_auth_manager()
    logger = get_activity_logger()

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user_info" not in st.session_state:
        st.session_state.user_info = None

# ── Shared helpers ────────────────────────────────────────────────────────────
SENT_MAP  = {"Positive":"#4ade80","Negative":"#f87171","Neutral":"#94a3b8"}
COLOR_A   = "#6366f1"
COLOR_B   = "#f5576c"
DARK_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#8b8fa8", family="DM Sans"),
    title_font=dict(color="#e8eaf0", family="Syne"),
    margin=dict(t=40, b=30, l=40, r=20),
)


def _fig(fig, **kw):
    """Apply dark layout to any plotly figure.
    Merges caller xaxis/yaxis overrides with dark defaults safely.
    """
    # Base axis defaults
    xaxis_base = dict(gridcolor="#1e2130")
    yaxis_base = dict(gridcolor="#1e2130")

    # Merge any caller-supplied xaxis/yaxis on top of the defaults
    if "xaxis" in kw:
        xaxis_base.update(kw.pop("xaxis"))
    if "yaxis" in kw:
        yaxis_base.update(kw.pop("yaxis"))

    fig.update_layout(
        **DARK_LAYOUT,
        xaxis=xaxis_base,
        yaxis=yaxis_base,
        **kw
    )
    return fig


# ════════════════════════════════════════════════════════════════════════════
# LOGIN
# ════════════════════════════════════════════════════════════════════════════
def login_page():
    st.markdown("""
    <div style="text-align:center;padding:2rem 0 1rem;">
        <span style="font-size:2.5rem;">📰</span>
        <h1 style="color:#ffffff;font-family:'Syne',sans-serif;font-size:1.8rem;margin:0.4rem 0;">AI-Powered Multi-Source Content Analytics Dashboard</h1>
        <p style="color:#6b7080;">Sign in to access your dashboard</p>
    </div>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 2, 1])
    with col:
        t1, t2 = st.tabs(["🔐 Login", "📝 Register"])

        with t1:
            username = st.text_input("Username", key="lu")
            password = st.text_input("Password", type="password", key="lp")
            ca, cb = st.columns(2)
            with ca:
                if st.button("🚀 Login", use_container_width=True, type="primary"):
                    if username and password:
                        user = auth.authenticate(username, password)
                        if user:
                            st.session_state.authenticated = True
                            st.session_state.user_info = user
                            logger.log_activity(username, "login", "Successful login")
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials")
                    else:
                        st.warning("Enter both fields")
            with cb:
                if st.button("🎯 Demo Login", use_container_width=True):
                    user = auth.authenticate("demo", "demo123")
                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user_info = user
                        logger.log_activity("demo", "login", "Demo login")
                        st.rerun()
            st.markdown("""
            <div style="background:#1a1d2e;border:1px solid #2a2d3e;border-radius:10px;
                        padding:0.8rem 1rem;margin-top:1rem;font-size:0.82rem;color:#8b8fa8;">
            <b style="color:#c7d2fe;">Demo credentials:</b><br>
            demo / demo123 &nbsp;|&nbsp; admin / admin123
            </div>""", unsafe_allow_html=True)

        with t2:
            nu = st.text_input("Username",         key="ru")
            nn = st.text_input("Full Name",        key="rn")
            ne = st.text_input("Email",            key="re")
            np_ = st.text_input("Password",        type="password", key="rp")
            nc = st.text_input("Confirm Password", type="password", key="rc")
            if st.button("📝 Create Account", use_container_width=True, type="primary"):
                if all([nu, nn, ne, np_]):
                    if np_ == nc:
                        if len(np_) >= 6:
                            ok = auth.register_user(nu, np_, nn, ne)
                            if ok:
                                logger.log_activity(nu, "registration", "New user registered")
                                st.success("✅ Account created! Please login.")
                            else:
                                st.error("❌ Username already exists")
                        else:
                            st.error("Password needs 6+ characters")
                    else:
                        st.error("Passwords don't match")
                else:
                    st.warning("Fill all fields")


# ════════════════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════════════════
def main():
    if AUTH_AVAILABLE and not st.session_state.authenticated:
        login_page()
        return

    user_name = st.session_state.user_info["name"] if AUTH_AVAILABLE and st.session_state.user_info else "Guest"
    st.markdown(f"""
    <div class="main-header">
        <h1>📰 AI-Powered Multi-Source Content Analytics Dashboard</h1>
        <p>M.Tech Project &nbsp;·&nbsp; Scraping · Sentiment · BERT · Comparison &nbsp;|&nbsp;
           Logged in as <b style="color:#c7d2fe;">{user_name}</b></p>
    </div>""", unsafe_allow_html=True)

    with st.sidebar:
        if AUTH_AVAILABLE and st.session_state.authenticated:
            u = st.session_state.user_info
            st.markdown(f"""
            <div class="user-info">
                <h3>👤 {u['name']}</h3>
                <p>@{u['username']}</p>
                <p>{u['email']}</p>
                <p>Role: {u['role'].title()}</p>
            </div>""", unsafe_allow_html=True)

        st.markdown("## 🗺️ Navigation")

        nav = [
            "🏠 Home",
            "🔍 Scrape News",
            "📊 Analysis Dashboard",
            "🤖 AI Sentiment (BERT)",
            "⚖️ Compare Datasets",
            "📋 Activity Log",
        ]
        if AUTH_AVAILABLE and st.session_state.authenticated:
            if st.session_state.user_info.get("role") == "admin":
                nav.append("🛡️ Admin Panel")

        page = st.radio("", nav, label_visibility="collapsed")

        st.markdown("---")
        st.markdown("### ⚙️ Modules")
        st.markdown(f"{'✅' if SCRAPER_AVAILABLE   else '❌'} Scraper")
        st.markdown(f"{'✅' if ANALYTICS_AVAILABLE  else '❌'} Analytics Engine")
        st.markdown(f"{'✅' if BERT_AVAILABLE        else '⚠️'} BERT")
        st.markdown(f"{'✅' if WORDCLOUD_AVAILABLE   else '⚠️'} Word Cloud")

        if "scraped_data" in st.session_state and not st.session_state["scraped_data"].empty:
            st.markdown("---")
            st.markdown(f"### 📦 In Memory\n**{len(st.session_state['scraped_data'])}** articles")

        if AUTH_AVAILABLE and st.session_state.authenticated:
            st.markdown("---")
            if st.button("🚪 Logout", use_container_width=True):
                logger.log_activity(st.session_state.user_info["username"], "logout", "User logged out")
                st.session_state.authenticated = False
                st.session_state.user_info = None
                st.rerun()

    routes = {
        "🏠 Home":                  home_page,
        "🔍 Scrape News":           scrape_news_page,
        "📊 Analysis Dashboard":    analysis_dashboard_page,
        "🤖 AI Sentiment (BERT)":   ai_sentiment_page,
        "⚖️ Compare Datasets":      compare_datasets_page,
        "📋 Activity Log":          activity_log_page,
        "🛡️ Admin Panel":           admin_panel_page,
    }
    routes.get(page, home_page)()


# ════════════════════════════════════════════════════════════════════════════
# HOME
# ════════════════════════════════════════════════════════════════════════════
def home_page():
    st.markdown("## 🏠 Welcome")
    c1, c2, c3, c4 = st.columns(4)
    for col, icon, title, desc in [
        (c1, "🔍", "Scrape News",    "Google News · BBC · Reuters"),
        (c2, "📊", "Analyze",        "VADER · Topics · Bias · Timeline"),
        (c3, "🤖", "BERT AI",        "Deep learning sentiment"),
        (c4, "⚖️", "Compare",        "Two datasets side-by-side"),
    ]:
        with col:
            st.markdown(f'<div class="metric-card"><h3>{icon} {title}</h3><p style="color:#8b8fa8;">{desc}</p></div>',
                        unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🏗️ System Architecture")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
**Data Collection**
- Google News RSS · BBC News · Reuters
- Deduplication & cleaning · Saved query history

**Processing**
- Pandas pipeline · TF-IDF vectorization · K-Means clustering
        """)
    with c2:
        st.markdown("""
**Analysis**
- VADER (rule-based) · BERT transformers
- HHI bias detection · Sentiment timeline

**Visualization**
- Interactive Plotly charts · Word cloud
- Dataset comparison · Activity log · Admin panel
        """)

    st.markdown("### 📈 Sample Charts")
    sd = pd.DataFrame({
        "source":    ["Google News"]*12 + ["BBC News"]*10 + ["Reuters"]*8,
        "sentiment": ["Positive"]*8 + ["Negative"]*6 + ["Neutral"]*16,
    })
    c1, c2 = st.columns(2)
    with c1:
        sc = sd["source"].value_counts().reset_index()
        sc.columns = ["source", "count"]
        fig = px.pie(sc, values="count", names="source", title="Source Distribution (Sample)",
                     color_discrete_sequence=["#6366f1","#818cf8","#a5b4fc"])
        fig.update_traces(textposition="inside", textinfo="percent+label", textfont_color="white")
        _fig(fig, height=280)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        sc2 = sd["sentiment"].value_counts().reset_index()
        sc2.columns = ["sentiment", "count"]
        fig = px.bar(sc2, x="sentiment", y="count", title="Sentiment Distribution (Sample)",
                     color="sentiment", color_discrete_map=SENT_MAP)
        _fig(fig, showlegend=False, height=280)
        st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════
# SCRAPE NEWS
# ════════════════════════════════════════════════════════════════════════════
def scrape_news_page():
    st.markdown("## 🔍 News Scraping Engine")

    if not SCRAPER_AVAILABLE:
        st.error("⚠️ Scraper not loaded. Ensure `advanced_news_scraper.py` is present.")
        return

    SAVED_QUERIES_FILE = "saved_queries.json"

    def load_saved_queries():
        if os.path.exists(SAVED_QUERIES_FILE):
            try:
                with open(SAVED_QUERIES_FILE) as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def save_query(q_text):
        queries = load_saved_queries()
        if not any(q["query"] == q_text for q in queries):
            queries.insert(0, {"query": q_text, "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M")})
            queries = queries[:20]
            try:
                with open(SAVED_QUERIES_FILE, "w") as f:
                    json.dump(queries, f, indent=2)
            except Exception:
                pass

    # Saved queries section
    saved = load_saved_queries()
    if saved:
        st.markdown("### 🕘 Saved Query History")
        sq_labels = [f"{q['query']}  ({q['saved_at']})" for q in saved]
        csa, csb = st.columns([3, 1])
        with csa:
            chosen = st.selectbox("Re-run a past query", ["— select —"] + sq_labels, key="sq_sel")
        with csb:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("▶️ Load", key="sq_load") and chosen != "— select —":
                idx = sq_labels.index(chosen)
                st.session_state["prefill_query"] = saved[idx]["query"]
                st.rerun()
        st.markdown("---")

    c1, c2 = st.columns(2)
    with c1:
        default_q = st.session_state.pop("prefill_query", "")
        query = st.text_input("🔎 Search Query", value=default_q,
                              placeholder="e.g., Artificial Intelligence, Bhopal")
    with c2:
        max_articles = st.slider("📄 Max Articles per Source", 5, 50, 15)

    st.markdown("### 📰 Select Sources")
    c1, c2, c3 = st.columns(3)
    with c1: gn = st.checkbox("Google News", value=True)
    with c2: bb = st.checkbox("BBC News",    value=True)
    with c3: rt = st.checkbox("Reuters",     value=True)
    sources = (["Google News"] if gn else []) + (["BBC News"] if bb else []) + (["Reuters"] if rt else [])

    st.markdown("### 📁 Or Upload CSV")
    up = st.file_uploader("Upload existing CSV", type=["csv"], key="sc_up")
    if up:
        try:
            df = pd.read_csv(up)
            st.session_state["scraped_data"] = df
            st.success(f"✅ Loaded {len(df)} articles from {up.name}")
            st.rerun()
        except Exception as e:
            st.error(str(e))

    if st.button("🚀 START SCRAPING", type="primary"):
        if not query:
            st.warning("⚠️ Enter a search query"); return
        if not sources:
            st.warning("⚠️ Select at least one source"); return
        with st.spinner("🔄 Scraping — this may take 20–40 seconds…"):
            try:
                scraper = AdvancedNewsScraper()
                df = scraper.scrape_all_sources(query=query, sources=sources,
                                                max_per_source=max_articles)
                if df.empty:
                    st.error("❌ No articles found. Try a different query."); return
                st.session_state["scraped_data"] = df
                st.session_state["query"] = query
                save_query(query)
                if AUTH_AVAILABLE and st.session_state.authenticated:
                    logger.log_activity(st.session_state.user_info["username"],
                                        "scrape_news", f"Scraped {len(df)} articles for '{query}'")
                st.success(f"✅ Scraped **{len(df)}** articles!")
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Articles", len(df))
                c2.metric("Sources", df["source"].nunique())
                c3.metric("Unique Titles", df["title"].nunique())
                st.dataframe(df[["title","source","published_date"]].head(20),
                             use_container_width=True, height=360)
                st.download_button("💾 Download CSV", df.to_csv(index=False),
                    file_name=f"scraped_{query}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv")
            except Exception as e:
                st.error(f"❌ Scraping failed: {e}")
                import traceback
                with st.expander("Error details"):
                    st.code(traceback.format_exc())

    if "scraped_data" in st.session_state and not st.session_state["scraped_data"].empty:
        st.markdown("---")
        st.info(f"💡 **{len(st.session_state['scraped_data'])} articles** in memory — go to Analysis Dashboard.")


# ════════════════════════════════════════════════════════════════════════════
# ANALYSIS DASHBOARD
# ════════════════════════════════════════════════════════════════════════════
def analysis_dashboard_page():
    st.markdown("## 📊 Analysis Dashboard")

    if "scraped_data" not in st.session_state or st.session_state["scraped_data"].empty:
        st.warning("⚠️ No data loaded. Scrape news or upload a CSV.")
        up = st.file_uploader("Upload CSV", type=["csv"], key="an_up")
        if up:
            try:
                df = pd.read_csv(up)
                st.session_state["scraped_data"] = df
                st.success(f"✅ Loaded {len(df)} articles"); st.rerun()
            except Exception as e:
                st.error(str(e))
        return

    if not ANALYTICS_AVAILABLE:
        st.error("⚠️ Analytics engine not loaded."); return

    df = st.session_state["scraped_data"].copy()

    with st.spinner("🔄 Running analysis…"):
        try:
            engine    = NewsAnalyticsEngine(df)
            engine.analyze_sentiment()
            topics    = engine.extract_topics(n_topics=5)
            bias_info = engine.detect_bias()
            keywords  = engine.analyze_keywords(top_n=25)
            insights  = engine.generate_insights()
            df        = engine.df
            if AUTH_AVAILABLE and st.session_state.authenticated:
                logger.log_activity(st.session_state.user_info["username"],
                                    "analysis", f"Analyzed {len(df)} articles")
        except Exception as e:
            st.error(f"❌ Analysis failed: {e}"); return

    avg_s = df["sentiment_score"].mean()
    pos_p = (df["sentiment"] == "Positive").sum() / len(df) * 100
    neg_p = (df["sentiment"] == "Negative").sum() / len(df) * 100
    src_n = df["source"].nunique() if "source" in df.columns else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    for col, lbl, val, clr in [
        (c1, "Total Articles",  str(len(df)),       "#818cf8"),
        (c2, "Avg Sentiment",   f"{avg_s:.3f}",     "#4ade80" if avg_s > 0 else "#f87171"),
        (c3, "Positive %",      f"{pos_p:.1f}%",    "#4ade80"),
        (c4, "Negative %",      f"{neg_p:.1f}%",    "#f87171"),
        (c5, "Sources",         str(src_n),         "#818cf8"),
    ]:
        with col:
            st.markdown(f'<div class="metric-card"><h4>{lbl}</h4>'
                        f'<h2 style="color:{clr};">{val}</h2></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "📊 Overview", "💬 Sentiment", "📈 Timeline",
        "🏷️ Topics", "☁️ Word Cloud", "🔑 Keywords", "📰 Articles"
    ])

    # TAB 1 — Overview
    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            sc = df["source"].value_counts()
            fig = px.pie(values=sc.values, names=sc.index,
                         title="Distribution by Source",
                         color_discrete_sequence=["#6366f1","#818cf8","#a5b4fc","#c7d2fe"])
            fig.update_traces(textposition="inside", textinfo="percent+label", textfont_color="white")
            _fig(fig, height=280, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            sc2 = df["sentiment"].value_counts()
            fig = px.bar(x=sc2.index, y=sc2.values, title="Sentiment Distribution",
                         color=sc2.index, color_discrete_map=SENT_MAP)
            _fig(fig, showlegend=False, height=280)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("### 💡 Auto-Generated Insights")
        for line in insights.split("\n"):
            line = line.strip()
            if line:
                st.markdown(
                    f'<div style="background:#13151c;border:1px solid #1e2130;border-left:3px solid #f59e0b;'
                    f'border-radius:0 12px 12px 0;padding:0.7rem 1rem;margin:0.4rem 0;'
                    f'font-size:0.87rem;color:#d4d8e8;">{line}</div>',
                    unsafe_allow_html=True)

    # TAB 2 — Sentiment
    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            sbs = df.groupby(["source","sentiment"]).size().reset_index(name="count")
            fig = px.bar(sbs, x="source", y="count", color="sentiment",
                         title="Sentiment by Source", barmode="group",
                         color_discrete_map=SENT_MAP)
            _fig(fig, height=300, xaxis=dict(gridcolor="#1e2130", tickangle=-25))
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig = px.histogram(df, x="sentiment_score", nbins=30,
                               title="Score Distribution",
                               color_discrete_sequence=["#6366f1"])
            fig.add_vline(x=0, line_dash="dash", line_color="#f87171",
                          annotation_text="Neutral", annotation_font_color="#f87171")
            _fig(fig, height=300)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("### ⚖️ Bias Detection")
        b1, b2, b3 = st.columns(3)
        bp = bias_info.get("average_bias_proxy", 0)
        bias_lbl = "🟢 Low" if bp < 0.25 else ("🟡 Moderate" if bp < 0.45 else "🔴 High")
        b1.metric("Bias Proxy Score",       f"{bp:.3f}",                         help="Lower is better")
        b2.metric("Sentiment Extremity",    f"{bias_info.get('sentiment_extremity',0):.3f}")
        b3.metric("Source Concentration",   f"{bias_info.get('source_concentration_hhi',0):.3f}", help="HHI index")
        st.markdown(
            f'<div style="background:#13151c;border:1px solid #1e2130;border-left:3px solid #6366f1;'
            f'border-radius:0 12px 12px 0;padding:0.7rem 1rem;margin-top:0.5rem;'
            f'font-size:0.87rem;color:#d4d8e8;">⚖️ Bias Assessment: <b>{bias_lbl}</b></div>',
            unsafe_allow_html=True)

    # TAB 3 — Timeline
    with tab3:
        st.markdown("### 📈 Sentiment Timeline")
        st.markdown("How did news tone change across publication dates?")

        if "published_date" in df.columns:
            try:
                tl = df.copy()
                tl["date"] = pd.to_datetime(tl["published_date"], errors="coerce")
                tl = tl.dropna(subset=["date"]).sort_values("date")

                if len(tl) >= 3:
                    tl["rolling"] = tl["sentiment_score"].rolling(window=min(5, len(tl)), min_periods=1).mean()

                    fig_tl = go.Figure()
                    for sent, clr in [("Positive","#4ade80"),("Negative","#f87171"),("Neutral","#94a3b8")]:
                        mask = tl["sentiment"] == sent
                        if mask.any():
                            fig_tl.add_trace(go.Scatter(
                                x=tl.loc[mask,"date"], y=tl.loc[mask,"sentiment_score"],
                                mode="markers", name=sent,
                                marker=dict(color=clr, size=7, opacity=0.7),
                                text=tl.loc[mask,"title"].str[:60],
                                hovertemplate="<b>%{text}</b><br>Score: %{y:.3f}<extra></extra>"
                            ))
                    fig_tl.add_trace(go.Scatter(
                        x=tl["date"], y=tl["rolling"], mode="lines",
                        name="Rolling Avg", line=dict(color="#f59e0b", width=2.5),
                        hovertemplate="Avg: %{y:.3f}<extra></extra>"
                    ))
                    fig_tl.add_hrect(y0=-0.05, y1=0.05,
                                     fillcolor="rgba(148,163,184,0.06)", line_width=0,
                                     annotation_text="Neutral zone",
                                     annotation_font_color="#8b8fa8",
                                     annotation_position="top left")
                    fig_tl.update_layout(**DARK_LAYOUT, height=380, hovermode="x unified",
                                         xaxis=dict(gridcolor="#1e2130", title="Publication Date"),
                                         yaxis=dict(gridcolor="#1e2130", title="Sentiment Score",
                                                    zeroline=True, zerolinecolor="#2a2d3e"))
                    st.plotly_chart(fig_tl, use_container_width=True)

                    tl["date_only"] = tl["date"].dt.date
                    daily = tl.groupby("date_only").agg(
                        avg_score=("sentiment_score","mean"),
                        count=("title","count")
                    ).reset_index()
                    fig_d = px.bar(daily, x="date_only", y="avg_score",
                                   title="Daily Average Sentiment",
                                   color="avg_score", color_continuous_scale="RdYlGn",
                                   hover_data=["count"],
                                   labels={"date_only":"Date","avg_score":"Avg Sentiment"})
                    _fig(fig_d, height=260, coloraxis_showscale=False)
                    st.plotly_chart(fig_d, use_container_width=True)
                else:
                    st.info("Need at least 3 articles with dates to draw a timeline.")
            except Exception as e:
                st.warning(f"Timeline could not be rendered: {e}")
        else:
            st.info("No `published_date` column found. Scrape fresh data to see the timeline.")

    # TAB 4 — Topics
    with tab4:
        st.markdown("### 🏷️ Discovered Topics (TF-IDF + K-Means)")
        if isinstance(topics, dict) and "error" not in topics:
            c1, c2 = st.columns(2)
            with c1:
                for tn, td in topics.items():
                    with st.expander(f"**{tn}** — {td['article_count']} articles"):
                        st.markdown("**Keywords:** " + " · ".join(td["keywords"][:8]))
                        for t in td["sample_titles"][:3]:
                            st.markdown(f"- {t}")
            with c2:
                td_dist = {k: v["article_count"] for k, v in topics.items()}
                fig = px.bar(x=list(td_dist.keys()), y=list(td_dist.values()),
                             title="Articles per Topic",
                             color=list(td_dist.values()), color_continuous_scale="Purples")
                _fig(fig, height=300, coloraxis_showscale=False)
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Not enough varied data for topic modeling (need ≥10 articles).")

    # TAB 5 — Word Cloud
    with tab5:
        if WORDCLOUD_AVAILABLE:
            all_text = " ".join(df["title"].fillna("").astype(str).tolist())
            stop = {"the","a","an","and","or","but","in","on","at","to","for","of","with",
                    "is","was","are","were","be","been","by","from","as","that","this","it",
                    "have","has","had","will","would","could","should","may","might",
                    "said","says","new","report","news","latest","top","first"}
            c1, c2 = st.columns([2,1])
            with c2:
                cmap_name = st.selectbox("Color scheme",
                    ["Dark Purple","Ocean Blue","Emerald","Fire"], key="wc_cmap")
                max_w = st.slider("Max words", 30, 100, 60, key="wc_mw")
            cmap = {"Dark Purple":"Purples","Ocean Blue":"Blues",
                    "Emerald":"Greens","Fire":"YlOrRd"}[cmap_name]
            try:
                wc = WordCloud(width=900, height=380, background_color="#0d0f14",
                               colormap=cmap, max_words=max_w,
                               stopwords=stop, collocations=False).generate(all_text)
                with c1:
                    fig_wc, ax = plt.subplots(figsize=(9,4))
                    ax.imshow(wc, interpolation="bilinear"); ax.axis("off")
                    fig_wc.patch.set_facecolor("#0d0f14")
                    st.pyplot(fig_wc); plt.close()
            except Exception as e:
                st.error(f"Word cloud failed: {e}")
        else:
            st.info("Install `wordcloud` and `matplotlib`:\n```\npip install wordcloud matplotlib\n```")

    # TAB 6 — Keywords
    with tab6:
        kw_df = pd.DataFrame(list(keywords.items()), columns=["word","count"])
        kw_df = kw_df.sort_values("count", ascending=True).tail(20)
        fig = px.bar(kw_df, x="count", y="word", orientation="h",
                     title="Top 20 Keywords by Frequency",
                     color="count", color_continuous_scale="Purples")
        _fig(fig, height=520, coloraxis_showscale=False, yaxis_title="", xaxis_title="Frequency")
        st.plotly_chart(fig, use_container_width=True)
        with st.expander("Full keyword table"):
            st.dataframe(pd.DataFrame(list(keywords.items()), columns=["Keyword","Frequency"])
                         .sort_values("Frequency", ascending=False),
                         use_container_width=True, hide_index=True)

    # TAB 7 — Articles
    with tab7:
        c1, c2, c3 = st.columns(3)
        with c1: sel_src  = st.selectbox("Source",    ["All"] + sorted(df["source"].unique().tolist()))
        with c2: sel_sent = st.selectbox("Sentiment", ["All"] + sorted(df["sentiment"].unique().tolist()))
        with c3: srch     = st.text_input("🔎 Search titles")
        fdf = df.copy()
        if sel_src  != "All": fdf = fdf[fdf["source"]    == sel_src]
        if sel_sent != "All": fdf = fdf[fdf["sentiment"] == sel_sent]
        if srch:              fdf = fdf[fdf["title"].str.contains(srch, case=False, na=False)]
        st.markdown(f"**{len(fdf)} articles**")
        for _, row in fdf.head(30).iterrows():
            clr = SENT_MAP.get(row["sentiment"], "#94a3b8")
            summary = str(row.get("summary",""))[:160]
            st.markdown(f"""
            <div class="article-card">
                <h4>{row['title']}</h4>
                <p><b>{row['source']}</b> &nbsp;|&nbsp;
                   <span style="color:{clr};font-weight:700;">{row['sentiment']}</span>
                   ({row['sentiment_score']:.3f}) &nbsp;|&nbsp;
                   {str(row.get('published_date',''))[:16]}</p>
                {f'<p>{summary}…</p>' if summary else ''}
                <a href="{row.get('url','#')}" target="_blank">Read →</a>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💾 Export")
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("📥 Download Analysis CSV", df.to_csv(index=False),
            file_name=f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv")
    with c2:
        report = engine.generate_full_report()
        st.download_button("📊 Download JSON Report", json.dumps(report, indent=2),
            file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", mime="application/json")


# ════════════════════════════════════════════════════════════════════════════
# BERT PAGE
# ════════════════════════════════════════════════════════════════════════════
def ai_sentiment_page():
    st.markdown("## 🤖 AI Sentiment Analysis (BERT)")

    if not BERT_AVAILABLE:
        st.warning("⚠️ BERT module not available.")
        st.info("Install: `pip install transformers torch`"); return

    st.markdown(
        '<div style="background:#13151c;border:1px solid #1e2130;border-left:3px solid #6366f1;'
        'border-radius:0 12px 12px 0;padding:0.8rem 1rem;margin-bottom:1rem;'
        'font-size:0.87rem;color:#d4d8e8;">🧠 <b>BERT</b> understands context bidirectionally — '
        '"not good" is correctly negative. Expect ~10–15% improvement over VADER on news text.</div>',
        unsafe_allow_html=True)

    if "scraped_data" not in st.session_state or st.session_state["scraped_data"].empty:
        st.warning("⚠️ No data. Scrape or upload articles first."); return

    df = st.session_state["scraped_data"].copy()
    st.markdown(f"**{len(df)} articles** ready for analysis.")

    c1, c2, c3 = st.columns(3)
    with c1: model_choice = st.selectbox("Model", ["distilbert","roberta","finbert"],
                                          help="distilbert=fastest · roberta=best for news · finbert=finance")
    with c2: batch_size   = st.slider("Batch Size", 4, 32, 8)
    with c3:
        st.markdown("<br>", unsafe_allow_html=True)
        run_btn = st.button("🚀 Run BERT Analysis", type="primary", use_container_width=True)

    if run_btn:
        with st.spinner(f"🤖 Running {model_choice} on {len(df)} articles…"):
            try:
                if "sentiment" not in df.columns and ANALYTICS_AVAILABLE:
                    tmp = NewsAnalyticsEngine(df); tmp.analyze_sentiment(); df = tmp.df
                analyzer = BERTSentimentAnalyzer(model_name=model_choice)
                df = analyzer.analyze_dataframe(df, text_column="title", batch_size=batch_size)
                st.session_state["bert_analyzed_data"] = df
                if AUTH_AVAILABLE and st.session_state.authenticated:
                    logger.log_activity(st.session_state.user_info["username"],
                                        "bert_analysis",
                                        f"Ran BERT analysis on {len(df)} articles using {model_choice}")
                st.success("✅ BERT analysis complete!")

                pos = (df["bert_sentiment"] == "Positive").sum()
                neg = (df["bert_sentiment"] == "Negative").sum()
                neu = (df["bert_sentiment"] == "Neutral").sum()
                c1, c2, c3 = st.columns(3)
                with c1: st.markdown(f'<div class="metric-card"><h4>Positive</h4><h2 style="color:#4ade80;">{pos} ({pos/len(df)*100:.1f}%)</h2></div>', unsafe_allow_html=True)
                with c2: st.markdown(f'<div class="metric-card"><h4>Negative</h4><h2 style="color:#f87171;">{neg} ({neg/len(df)*100:.1f}%)</h2></div>', unsafe_allow_html=True)
                with c3: st.markdown(f'<div class="metric-card"><h4>Neutral</h4><h2 style="color:#94a3b8;">{neu} ({neu/len(df)*100:.1f}%)</h2></div>', unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    bc = df["bert_sentiment"].value_counts().reset_index()
                    bc.columns = ["sentiment","count"]
                    fig = px.pie(bc, values="count", names="sentiment",
                                 title=f"BERT Distribution ({model_choice})",
                                 color="sentiment", color_discrete_map=SENT_MAP)
                    fig.update_traces(textposition="inside", textinfo="percent+label", textfont_color="white")
                    _fig(fig, height=280, showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
                with c2:
                    if "sentiment" in df.columns:
                        trad = df["sentiment"].value_counts()
                        bert = df["bert_sentiment"].value_counts()
                        all_l = sorted(set(list(trad.index)+list(bert.index)))
                        comp = pd.DataFrame({
                            "Sentiment": all_l*2,
                            "Count": [trad.get(l,0) for l in all_l]+[bert.get(l,0) for l in all_l],
                            "Method": ["VADER"]*len(all_l)+[f"BERT ({model_choice})"]*len(all_l)
                        })
                        fig = px.bar(comp, x="Sentiment", y="Count", color="Method",
                                     barmode="group", title="VADER vs BERT",
                                     color_discrete_sequence=["#94a3b8","#6366f1"])
                        _fig(fig, height=280)
                        st.plotly_chart(fig, use_container_width=True)

                if "bert_score" in df.columns:
                    fig = px.histogram(df, x="bert_score", nbins=25, color="bert_sentiment",
                                       title="BERT Confidence Score Distribution",
                                       color_discrete_map=SENT_MAP)
                    _fig(fig, height=260)
                    st.plotly_chart(fig, use_container_width=True)

                show_cols = ["title","bert_sentiment","bert_score"]
                if "sentiment" in df.columns:
                    show_cols = ["title","sentiment","bert_sentiment","bert_score"]
                st.markdown("### 📋 Sample Results")
                st.dataframe(df[show_cols].head(15), use_container_width=True, hide_index=True)
                st.download_button("📥 Download BERT CSV", df.to_csv(index=False),
                    file_name=f"bert_{model_choice}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv")
            except Exception as e:
                st.error(f"❌ BERT failed: {e}")
                import traceback
                with st.expander("Error details"): st.code(traceback.format_exc())

    elif "bert_analyzed_data" in st.session_state:
        st.info("✅ Previous BERT results available. Run again to refresh.")
        df_p = st.session_state["bert_analyzed_data"]
        pos = (df_p["bert_sentiment"] == "Positive").sum()
        neg = (df_p["bert_sentiment"] == "Negative").sum()
        neu = (df_p["bert_sentiment"] == "Neutral").sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("Positive", f"{pos} ({pos/len(df_p)*100:.1f}%)")
        c2.metric("Negative", f"{neg} ({neg/len(df_p)*100:.1f}%)")
        c3.metric("Neutral",  f"{neu} ({neu/len(df_p)*100:.1f}%)")


# ════════════════════════════════════════════════════════════════════════════
# COMPARE DATASETS
# ════════════════════════════════════════════════════════════════════════════
def compare_datasets_page():
    st.markdown("## ⚖️ Dataset Comparison")
    st.markdown("Upload two scraped CSVs and compare sentiment, bias, topics, and keywords side by side.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="ds-header-a">📂 Dataset A</div>', unsafe_allow_html=True)
        file_a = st.file_uploader("Upload Dataset A", type=["csv"], key="cmp_a")
    with c2:
        st.markdown('<div class="ds-header-b">📂 Dataset B</div>', unsafe_allow_html=True)
        file_b = st.file_uploader("Upload Dataset B", type=["csv"], key="cmp_b")

    c1, c2 = st.columns(2)
    with c1: label_a = st.text_input("Name for Dataset A", value="Dataset A", key="lbl_a")
    with c2: label_b = st.text_input("Name for Dataset B", value="Dataset B", key="lbl_b")

    if not file_a or not file_b:
        st.info("💡 Upload both CSVs above.\n\n**Tip:** Scrape the same topic on two different dates to see how sentiment shifted over time.")
        return

    try:
        df_a = pd.read_csv(file_a)
        df_b = pd.read_csv(file_b)
    except Exception as e:
        st.error(f"❌ Could not read files: {e}"); return

    for name, df in [(label_a, df_a), (label_b, df_b)]:
        if "title" not in df.columns:
            st.error(f"❌ {name} has no `title` column."); return

    if not ANALYTICS_AVAILABLE:
        st.error("⚠️ Analytics engine not loaded."); return

    with st.spinner("🔄 Analysing both datasets…"):
        try:
            def run_analysis(df):
                eng = NewsAnalyticsEngine(df.copy())
                eng.analyze_sentiment()
                topics   = eng.extract_topics(n_topics=5)
                bias     = eng.detect_bias()
                keywords = eng.analyze_keywords(top_n=20)
                insights = eng.generate_insights()
                return eng.df, topics, bias, keywords, insights

            df_a, topics_a, bias_a, kw_a, ins_a = run_analysis(df_a)
            df_b, topics_b, bias_b, kw_b, ins_b = run_analysis(df_b)
        except Exception as e:
            st.error(f"❌ Analysis failed: {e}"); return

    if AUTH_AVAILABLE and st.session_state.authenticated:
        logger.log_activity(st.session_state.user_info["username"], "comparison",
                            f"Compared '{label_a}' ({len(df_a)}) vs '{label_b}' ({len(df_b)})")

    def pct(df, lbl): return round((df["sentiment"] == lbl).sum() / max(len(df),1) * 100, 1)

    avg_a = round(float(df_a["sentiment_score"].mean()), 3)
    avg_b = round(float(df_b["sentiment_score"].mean()), 3)
    pos_a, pos_b = pct(df_a,"Positive"), pct(df_b,"Positive")
    neg_a, neg_b = pct(df_a,"Negative"), pct(df_b,"Negative")
    bp_a  = round(bias_a.get("average_bias_proxy",0), 3)
    bp_b  = round(bias_b.get("average_bias_proxy",0), 3)
    ex_a  = round(bias_a.get("sentiment_extremity",0), 3)
    ex_b  = round(bias_b.get("sentiment_extremity",0), 3)
    hh_a  = round(bias_a.get("source_concentration_hhi",0), 3)
    hh_b  = round(bias_b.get("source_concentration_hhi",0), 3)

    def metric_pair(lbl, va, vb, fmt="{:.3f}", higher_better=True):
        fva = fmt.format(va) if isinstance(va,(int,float)) else str(va)
        fvb = fmt.format(vb) if isinstance(vb,(int,float)) else str(vb)
        try: a_wins = (va > vb) if higher_better else (va < vb)
        except: a_wins = False
        ba = '<span class="winner">✦ better</span>' if a_wins else ""
        bb = '<span class="winner">✦ better</span>' if not a_wins else ""
        c1, c2 = st.columns(2)
        with c1: st.markdown(f'<div class="cmp-metric"><div class="cmp-label">{lbl}</div><div class="cmp-value" style="color:{COLOR_A};">{fva}{ba}</div></div>', unsafe_allow_html=True)
        with c2: st.markdown(f'<div class="cmp-metric"><div class="cmp-label">{lbl}</div><div class="cmp-value" style="color:{COLOR_B};">{fvb}{bb}</div></div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1: st.markdown(f'<div class="ds-header-a">📊 {label_a} · {len(df_a)} articles</div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="ds-header-b">📊 {label_b} · {len(df_b)} articles</div>', unsafe_allow_html=True)

    t1,t2,t3,t4,t5,t6 = st.tabs(["📊 Overview","💬 Sentiment","⚖️ Bias & Tone","🏷️ Topics","🔑 Keywords","💡 Insights & Delta"])

    with t1:
        st.markdown("### 📈 Key Metrics")
        metric_pair("Total Articles",  len(df_a), len(df_b), fmt="{}")
        metric_pair("Avg Sentiment",   avg_a, avg_b)
        metric_pair("Positive %",      pos_a, pos_b, fmt="{:.1f}%")
        metric_pair("Negative %",      neg_a, neg_b, fmt="{:.1f}%", higher_better=False)

        st.markdown("<br>", unsafe_allow_html=True)
        labels_order = ["Positive","Neutral","Negative"]
        fig_ov = go.Figure()
        fig_ov.add_trace(go.Bar(name=label_a, x=labels_order,
                                y=[pct(df_a,l) for l in labels_order],
                                marker_color=COLOR_A, opacity=0.85,
                                text=[f"{pct(df_a,l):.1f}%" for l in labels_order], textposition="outside"))
        fig_ov.add_trace(go.Bar(name=label_b, x=labels_order,
                                y=[pct(df_b,l) for l in labels_order],
                                marker_color=COLOR_B, opacity=0.85,
                                text=[f"{pct(df_b,l):.1f}%" for l in labels_order], textposition="outside"))
        _fig(fig_ov, barmode="group", height=320, yaxis_title="% of articles",
             legend=dict(orientation="h", y=1.1, bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig_ov, use_container_width=True)

        c1, c2 = st.columns(2)
        for col, df_x, lbl in [(c1,df_a,label_a),(c2,df_b,label_b)]:
            with col:
                sc = df_x["sentiment"].value_counts().reset_index(); sc.columns=["sentiment","count"]
                fig = px.pie(sc, values="count", names="sentiment", title=f"{lbl} — Split",
                             color="sentiment", color_discrete_map=SENT_MAP)
                fig.update_traces(textposition="inside", textinfo="percent+label", textfont_color="white")
                _fig(fig, height=260, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)

    with t2:
        c1, c2 = st.columns(2)
        for col, df_x, lbl, clr in [(c1,df_a,label_a,COLOR_A),(c2,df_b,label_b,COLOR_B)]:
            with col:
                fig = px.histogram(df_x, x="sentiment_score", nbins=25,
                                   title=f"{lbl} — Score Distribution",
                                   color_discrete_sequence=[clr])
                fig.add_vline(x=0, line_dash="dash", line_color="red", annotation_text="Neutral")
                _fig(fig, height=270)
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("### 🎻 Violin — Full Distribution Shape")
        try:
            fig_v = go.Figure()
            for lbl, df_x, clr in [(label_a,df_a,COLOR_A),(label_b,df_b,COLOR_B)]:
                fig_v.add_trace(go.Violin(y=df_x["sentiment_score"], name=lbl,
                                          box_visible=True, meanline_visible=True,
                                          fillcolor=clr, opacity=0.6, line_color=clr))
            _fig(fig_v, height=320, yaxis_title="Sentiment Score")
            st.plotly_chart(fig_v, use_container_width=True)
        except: st.info("Need more data points for violin chart.")

        if "source" in df_a.columns and "source" in df_b.columns:
            st.markdown("### 📰 Sentiment by Source")
            c1, c2 = st.columns(2)
            for col, df_x, lbl in [(c1,df_a,label_a),(c2,df_b,label_b)]:
                with col:
                    sbs = df_x.groupby(["source","sentiment"]).size().reset_index(name="count")
                    fig = px.bar(sbs, x="source", y="count", color="sentiment",
                                 title=lbl, barmode="group", color_discrete_map=SENT_MAP)
                    _fig(fig, height=280, xaxis=dict(gridcolor="#1e2130", tickangle=-30))
                    st.plotly_chart(fig, use_container_width=True)

    with t3:
        st.markdown("### ⚖️ Bias Metrics")
        metric_pair("Bias Proxy Score",        bp_a, bp_b, higher_better=False)
        metric_pair("Sentiment Extremity",     ex_a, ex_b, higher_better=False)
        metric_pair("Source Concentration HHI", hh_a, hh_b, higher_better=False)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🕸️ Radar Chart — Bias Profile")
        cats = ["Bias Proxy","Extremity","HHI","Neg %","Pos %"]
        va   = [bp_a, ex_a, hh_a, neg_a/100, pos_a/100]
        vb   = [bp_b, ex_b, hh_b, neg_b/100, pos_b/100]
        fig_r = go.Figure()
        for lbl, vals, clr in [(label_a,va,COLOR_A),(label_b,vb,COLOR_B)]:
            fig_r.add_trace(go.Scatterpolar(r=vals+[vals[0]], theta=cats+[cats[0]],
                                            fill="toself", name=lbl,
                                            line_color=clr, fillcolor=clr, opacity=0.3))
        fig_r.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0,1]),
                                       bgcolor="rgba(0,0,0,0)"),
                            paper_bgcolor="rgba(0,0,0,0)", height=380,
                            font=dict(color="#8b8fa8"), margin=dict(t=30,b=30,l=40,r=40))
        st.plotly_chart(fig_r, use_container_width=True)

        def tone_lbl(avg): return "🟢 Positive" if avg>0.15 else ("🔴 Negative" if avg<-0.15 else "🟡 Neutral")
        def bias_lbl(bp):  return "🟢 Low" if bp<0.25 else ("🟡 Moderate" if bp<0.45 else "🔴 High")

        c1, c2 = st.columns(2)
        with c1: st.markdown(f'<div class="insight-cmp"><b>{label_a}</b><br>Tone: <b>{tone_lbl(avg_a)}</b><br>Bias: <b>{bias_lbl(bp_a)}</b><br>Avg score: <b>{avg_a:.3f}</b></div>', unsafe_allow_html=True)
        with c2: st.markdown(f'<div class="insight-cmp insight-cmp-b"><b>{label_b}</b><br>Tone: <b>{tone_lbl(avg_b)}</b><br>Bias: <b>{bias_lbl(bp_b)}</b><br>Avg score: <b>{avg_b:.3f}</b></div>', unsafe_allow_html=True)

    with t4:
        c1, c2 = st.columns(2)
        for col, topics, lbl in [(c1,topics_a,label_a),(c2,topics_b,label_b)]:
            with col:
                st.markdown(f"**{lbl}**")
                if isinstance(topics, dict) and "error" not in topics:
                    td = {k: v["article_count"] for k,v in topics.items()}
                    fig = px.bar(x=list(td.values()), y=list(td.keys()), orientation="h",
                                 title=f"{lbl} Topics", color=list(td.values()),
                                 color_continuous_scale="Purples")
                    _fig(fig, height=260, coloraxis_showscale=False, yaxis_title="", xaxis_title="Articles")
                    st.plotly_chart(fig, use_container_width=True)
                    for tn, td_data in topics.items():
                        with st.expander(f"{tn} — {td_data['article_count']} articles"):
                            st.markdown("**Keywords:** " + " · ".join(td_data["keywords"][:7]))
                else:
                    st.info("Not enough data for topic modeling.")

    with t5:
        c1, c2 = st.columns(2)
        for col, kw, lbl, cscale in [(c1,kw_a,label_a,"Purples"),(c2,kw_b,label_b,"RdPu")]:
            with col:
                kdf = pd.DataFrame(list(kw.items()), columns=["word","count"])\
                        .sort_values("count", ascending=True).tail(15)
                fig = px.bar(kdf, x="count", y="word", orientation="h",
                             title=f"{lbl} — Top 15",
                             color="count", color_continuous_scale=cscale)
                _fig(fig, height=380, coloraxis_showscale=False, yaxis_title="", xaxis_title="Frequency")
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("### 🔀 Shared vs Unique Keywords")
        set_a, set_b = set(kw_a.keys()), set(kw_b.keys())
        shared, only_a, only_b = sorted(set_a&set_b), sorted(set_a-set_b), sorted(set_b-set_a)
        c1, c2, c3 = st.columns(3)
        with c1: st.metric("Shared", len(shared)); st.caption(", ".join(shared[:12]) if shared else "—")
        with c2: st.metric(f"Only in {label_a}", len(only_a)); st.caption(", ".join(only_a[:12]) if only_a else "—")
        with c3: st.metric(f"Only in {label_b}", len(only_b)); st.caption(", ".join(only_b[:12]) if only_b else "—")

    with t6:
        c1, c2 = st.columns(2)
        for col, ins, lbl, extra_cls in [(c1,ins_a,label_a,""),(c2,ins_b,label_b," insight-cmp-b")]:
            with col:
                st.markdown(f"**{lbl}**")
                for line in ins.split("\n"):
                    line = line.strip()
                    if line:
                        st.markdown(f'<div class="insight-cmp{extra_cls}">{line}</div>', unsafe_allow_html=True)

        st.markdown("### 📐 Delta Summary (A minus B)")
        def delta_line(metric, val, higher_better=True):
            direction = "higher" if val > 0 else "lower"
            winner = label_a if (val>0)==higher_better else label_b
            return (f"<b>{metric}:</b> {label_a} is <b>{abs(val):.3g}</b> points "
                    f"{direction} than {label_b}. <i>({winner} performs better)</i>")
        for line in [
            delta_line("Avg Sentiment", round(avg_a-avg_b,3), True),
            delta_line("Positive %",    round(pos_a-pos_b,1), True),
            delta_line("Negative %",    round(neg_a-neg_b,1), False),
            delta_line("Bias Score",    round(bp_a-bp_b,3),   False),
        ]:
            st.markdown(f'<div class="insight-cmp">{line}</div>', unsafe_allow_html=True)

        st.markdown("---")
        df_a["_dataset"] = label_a; df_b["_dataset"] = label_b
        all_cols = list(dict.fromkeys(list(df_a.columns)+list(df_b.columns)))
        merged = pd.concat([df_a.reindex(columns=all_cols), df_b.reindex(columns=all_cols)], ignore_index=True)
        st.download_button("📥 Download Merged CSV", merged.to_csv(index=False),
            file_name=f"comparison_{label_a}_vs_{label_b}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv")


# ════════════════════════════════════════════════════════════════════════════
# ACTIVITY LOG
# ════════════════════════════════════════════════════════════════════════════
def activity_log_page():
    st.markdown("## 📋 Activity Log")

    if not AUTH_AVAILABLE:
        st.warning("⚠️ Authentication module not loaded — activity logging unavailable.")
        return

    logs = logger.get_recent_activity(limit=500)
    if not logs:
        st.info("No activity recorded yet.")
        return

    log_df = pd.DataFrame(logs)
    log_df["timestamp"] = pd.to_datetime(log_df["timestamp"])
    log_df = log_df.sort_values("timestamp", ascending=False)

    c1,c2,c3,c4,c5 = st.columns(5)
    for col, lbl, val, clr in [
        (c1, "Logins",    (log_df["activity"]=="login").sum(),        "#818cf8"),
        (c2, "Scrapes",   (log_df["activity"]=="scrape_news").sum(),  "#34d399"),
        (c3, "Analyses",  (log_df["activity"]=="analysis").sum(),     "#f59e0b"),
        (c4, "BERT Runs", (log_df["activity"]=="bert_analysis").sum(),"#f472b6"),
        (c5, "Users",     log_df["username"].nunique(),               "#60a5fa"),
    ]:
        with col:
            st.markdown(f'<div class="metric-card"><h4>{lbl}</h4><h2 style="color:{clr};">{val}</h2></div>',
                        unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        ac = log_df["activity"].value_counts().reset_index(); ac.columns=["activity","count"]
        fig = px.bar(ac, x="activity", y="count", title="Activity Breakdown",
                     color="count", color_continuous_scale="Purples")
        _fig(fig, height=280, coloraxis_showscale=False,
             xaxis=dict(gridcolor="#1e2130", tickangle=-30))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        uc = log_df["username"].value_counts().reset_index(); uc.columns=["user","count"]
        fig = px.pie(uc, values="count", names="user", title="Activity by User",
                     color_discrete_sequence=["#6366f1","#818cf8","#34d399","#f59e0b","#f472b6"])
        fig.update_traces(textposition="inside", textinfo="percent+label", textfont_color="white")
        _fig(fig, height=280, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 📜 Log Entries")
    c1, c2 = st.columns(2)
    with c1: uf = st.selectbox("Filter by user",     ["All"] + sorted(log_df["username"].unique().tolist()))
    with c2: af = st.selectbox("Filter by activity", ["All"] + sorted(log_df["activity"].unique().tolist()))
    flog = log_df.copy()
    if uf != "All": flog = flog[flog["username"] == uf]
    if af != "All": flog = flog[flog["activity"] == af]

    ACT_COLORS = {
        "login":"#818cf8","logout":"#94a3b8","scrape_news":"#34d399",
        "analysis":"#f59e0b","bert_analysis":"#f472b6",
        "registration":"#60a5fa","comparison":"#a78bfa",
    }

    st.markdown('<div class="log-wrap">', unsafe_allow_html=True)
    for _, row in flog.head(80).iterrows():
        clr = ACT_COLORS.get(row["activity"], "#8b8fa8")
        ts  = row["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        st.markdown(f"""
        <div class="log-row">
            <span class="log-time">{ts}</span>
            <span class="log-user">{row['username']}</span>
            <span class="log-activity" style="color:{clr};">{row['activity']}</span>
            <span class="log-detail">{row.get('details','')}</span>
        </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.download_button("📥 Export Activity Log CSV", log_df.to_csv(index=False),
        file_name=f"activity_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv")


# ════════════════════════════════════════════════════════════════════════════
# ADMIN PANEL
# ════════════════════════════════════════════════════════════════════════════
def admin_panel_page():
    st.markdown("## 🛡️ Admin Panel")

    if not AUTH_AVAILABLE:
        st.warning("⚠️ Authentication module not loaded."); return

    if not st.session_state.authenticated or st.session_state.user_info.get("role") != "admin":
        st.error("🔒 Access denied. Admin role required."); return

    all_users = auth.get_all_users()

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Users",   len(all_users))
    c2.metric("Admin Accounts", sum(1 for u in all_users.values() if u.get("role")=="admin"))
    c3.metric("Regular Users",  sum(1 for u in all_users.values() if u.get("role")!="admin"))

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 👥 User Accounts")

    for uname, udata in all_users.items():
        role     = udata.get("role","user")
        initials = "".join(p[0].upper() for p in udata.get("name","?").split()[:2])
        role_cls = "role-admin" if role=="admin" else "role-user"
        created  = udata.get("created_at","—")[:10]

        col_info, col_action = st.columns([4,1])
        with col_info:
            st.markdown(f"""
            <div class="admin-user-card">
                <div style="width:40px;height:40px;border-radius:50%;
                            background:linear-gradient(135deg,#6366f1,#818cf8);
                            display:flex;align-items:center;justify-content:center;
                            font-weight:700;font-size:0.9rem;color:white;flex-shrink:0;">
                    {initials}
                </div>
                <div style="flex:1;">
                    <div style="color:#e8eaf0;font-weight:600;font-size:0.92rem;">
                        {udata.get('name','—')}
                        <span class="role-badge {role_cls}">{role.title()}</span>
                    </div>
                    <div style="color:#8b8fa8;font-size:0.78rem;">@{uname} · {udata.get('email','—')} · Joined {created}</div>
                </div>
            </div>""", unsafe_allow_html=True)
        with col_action:
            st.markdown("<br>", unsafe_allow_html=True)
            if uname != "admin" and uname != st.session_state.user_info["username"]:
                if st.button(f"🗑️ Delete", key=f"del_{uname}"):
                    if auth.delete_user(uname):
                        st.success(f"✅ Deleted user {uname}")
                        logger.log_activity(st.session_state.user_info["username"],
                                            "admin_delete", f"Deleted user '{uname}'")
                        st.rerun()
                    else:
                        st.error("Failed to delete user")

    st.markdown("---")
    st.markdown("### ➕ Create New User")
    with st.form("admin_create_user"):
        c1, c2 = st.columns(2)
        with c1:
            nu = st.text_input("Username")
            nn = st.text_input("Full Name")
        with c2:
            ne = st.text_input("Email")
            nr = st.selectbox("Role", ["user","admin"])
        np_ = st.text_input("Password", type="password")
        if st.form_submit_button("➕ Create User", type="primary"):
            if nu and nn and ne and np_:
                ok = auth.register_user(nu, np_, nn, ne, role=nr)
                if ok:
                    logger.log_activity(st.session_state.user_info["username"],
                                        "admin_create", f"Created user '{nu}' with role '{nr}'")
                    st.success(f"✅ User '{nu}' created successfully!")
                    st.rerun()
                else:
                    st.error("❌ Username already exists")
            else:
                st.warning("Fill all fields")


# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    main()