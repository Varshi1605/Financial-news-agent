"""
Alpha Vantage API integration for news and sentiment data using MCP.
"""
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging


logger = logging.getLogger(__name__)


class AlphaVantageClient:
   """Client for Alpha Vantage API using MCP tools."""
  
   def __init__(self, api_key: str):
       """
       Initialize Alpha Vantage client.
      
       Args:
           api_key: Alpha Vantage API key (not used with MCP but kept for compatibility)
       """
       self.api_key = api_key
       logger.info("AlphaVantageClient initialized with MCP integration")
  
   def get_news_sentiment(self, ticker: str, limit: int = 10) -> Dict[str, Any]:
       """
       Get news and sentiment for a ticker using MCP.
      
       Args:
           ticker: Stock ticker symbol (e.g., 'TSLA')
           limit: Maximum number of news items to return
          
       Returns:
           Dictionary containing news articles and sentiment data
       """
       try:
           # Use MCP to get news sentiment
           import mcp_tools
          
           result = mcp_tools.call_alpha_vantage_mcp(
               tool_name="NEWS_SENTIMENT",
               arguments={"tickers": ticker, "limit": str(limit)}
           )
          
           if not result or "feed" not in result:
               logger.warning(f"No news feed found for {ticker}")
               return {"feed": [], "sentiment_score": 0.0, "sentiment_label": "Neutral"}
          
           # Process sentiment
           articles = result.get("feed", [])
           sentiment_data = self._calculate_overall_sentiment(articles, ticker)
          
           return {
               "feed": articles[:limit],
               "sentiment_score": sentiment_data["score"],
               "sentiment_label": sentiment_data["label"],
               "ticker": ticker,
           }
          
       except Exception as e:
           logger.error(f"Error fetching news sentiment for {ticker}: {e}")
           return {"feed": [], "sentiment_score": 0.0, "sentiment_label": "Error"}
  
   def _calculate_overall_sentiment(self, articles: List[Dict], ticker: str) -> Dict[str, Any]:
       """
       Calculate overall sentiment from news articles.
      
       Args:
           articles: List of news articles
           ticker: Stock ticker symbol
          
       Returns:
           Dictionary with sentiment score and label
       """
       if not articles:
           return {"score": 0.0, "label": "Neutral"}
      
       scores = []
       for article in articles:
           ticker_sentiments = article.get("ticker_sentiment", [])
           for ts in ticker_sentiments:
               if ts.get("ticker") == ticker:
                   score = float(ts.get("ticker_sentiment_score", 0.0))
                   scores.append(score)
      
       if not scores:
           return {"score": 0.0, "label": "Neutral"}
      
       avg_score = sum(scores) / len(scores)
      
       # Determine label based on score
       if avg_score > 0.15:
           label = "Bullish"
       elif avg_score < -0.15:
           label = "Bearish"
       else:
           label = "Neutral"
      
       return {"score": round(avg_score, 4), "label": label}
  
   def get_top_gainers_losers(self) -> Dict[str, Any]:
       """
       Get top gainers and losers using MCP.
      
       Returns:
           Dictionary containing market movers
       """
       try:
           from . import mcp_tools
          
           result = mcp_tools.call_alpha_vantage_mcp(
               tool_name="TOP_GAINERS_LOSERS",
               arguments={}
           )
          
           return result if result else {}
          
       except Exception as e:
           logger.error(f"Error fetching top gainers/losers: {e}")
           return {}
  
   def get_global_quote(self, ticker: str) -> Dict[str, Any]:
       """
       Get real-time quote for a ticker using MCP.
      
       Args:
           ticker: Stock ticker symbol
          
       Returns:
           Dictionary containing quote data
       """
       try:
           from . import mcp_tools
          
           result = mcp_tools.call_alpha_vantage_mcp(
               tool_name="GLOBAL_QUOTE",
               arguments={"symbol": ticker}
           )
          
           return result if result else {}
          
       except Exception as e:
           logger.error(f"Error fetching global quote for {ticker}: {e}")
           return {}
  
   def close(self):
       """Close the session (compatibility method)."""
       pass