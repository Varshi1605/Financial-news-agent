"""
News aggregator for fetching news from WSJ, CNBC, and BBC.
"""
import requests
import feedparser
from bs4 import BeautifulSoup
from typing import List, Dict, Any
import logging
from datetime import datetime
import urllib3


# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


logger = logging.getLogger(__name__)




class NewsAggregator:
   """Aggregate news from multiple sources (WSJ, CNBC, BBC)."""
  
   def __init__(self):
       """Initialize news aggregator."""
       self.session = requests.Session()
       self.session.headers.update({
           "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
       })
       self.session.verify = False  # Disable SSL verification
  
   def get_bbc_business_news(self, limit: int = 5) -> List[Dict[str, Any]]:
       """
       Get business news from BBC.
      
       Args:
           limit: Maximum number of articles
          
       Returns:
           List of news articles
       """
       try:
           # BBC Business RSS feed
           feed_url = "http://feeds.bbci.co.uk/news/business/rss.xml"
           feed = feedparser.parse(feed_url)
          
           articles = []
           for entry in feed.entries[:limit]:
               articles.append({
                   "title": entry.title,
                   "link": entry.link,
                   "source": "BBC Business",
                   "published": entry.get("published", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                   "summary": entry.get("summary", ""),
               })
          
           return articles
          
       except Exception as e:
           logger.error(f"Error fetching BBC news: {e}")
           return []
  
   def get_cnbc_news(self, ticker: str, limit: int = 5) -> List[Dict[str, Any]]:
       """
       Get news from CNBC RSS feed.
      
       Args:
           ticker: Stock ticker symbol
           limit: Maximum number of articles
          
       Returns:
           List of news articles
       """
       try:
           # CNBC Top News RSS feed
           feed_url = "https://www.cnbc.com/id/100003114/device/rss/rss.html"
           feed = feedparser.parse(feed_url)
          
           articles = []
           for entry in feed.entries[:limit]:
               articles.append({
                   "title": entry.title,
                   "link": entry.link,
                   "source": "CNBC",
                   "published": entry.get("published", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                   "summary": entry.get("summary", ""),
               })
          
           return articles
          
       except Exception as e:
           logger.error(f"Error fetching CNBC news: {e}")
           return []
  
   def get_wsj_news(self, limit: int = 5) -> List[Dict[str, Any]]:
       """
       Get news from Wall Street Journal RSS feed.
      
       Args:
           limit: Maximum number of articles
          
       Returns:
           List of news articles
       """
       try:
           # WSJ Markets RSS feed
           feed_url = "https://feeds.a.dj.com/rss/RSSMarketsMain.xml"
           feed = feedparser.parse(feed_url)
          
           articles = []
           for entry in feed.entries[:limit]:
               articles.append({
                   "title": entry.title,
                   "link": entry.link,
                   "source": "Wall Street Journal",
                   "published": entry.get("published", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                   "summary": entry.get("summary", ""),
               })
          
           return articles
          
       except Exception as e:
           logger.error(f"Error fetching WSJ news: {e}")
           return []
  
   def aggregate_all_news(self, ticker: str, limit: int = 10) -> List[Dict[str, Any]]:
       """
       Aggregate news from all sources.
      
       Args:
           ticker: Stock ticker symbol
           limit: Maximum total number of articles
          
       Returns:
           Combined list of news articles from all sources
       """
       all_news = []
      
       # Fetch from all sources (WSJ, CNBC, BBC)
       all_news.extend(self.get_wsj_news(limit=4))
       all_news.extend(self.get_cnbc_news(ticker, limit=4))
       all_news.extend(self.get_bbc_business_news(limit=3))
      
       # Filter ticker-related news by ticker symbol
       search_terms = [ticker.lower()]
      
       # Filter ticker-related news (search for ticker symbol)
       ticker_news = []
       for article in all_news:
           title_lower = article.get("title", "").lower()
           summary_lower = article.get("summary", "").lower()
          
           # Check if ticker appears in title or summary
           if any(term in title_lower or term in summary_lower for term in search_terms):
               ticker_news.append(article)
      
       # If no ticker-specific news, return general market news
       result = ticker_news if ticker_news else all_news
      
       return result[:limit]
  
   def close(self):
       """Close the session."""
       self.session.close()