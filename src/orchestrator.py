"""
Financial data orchestrator - coordinates all data sources.
"""
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime


from alpha_vantage_client import AlphaVantageClient
from news_aggregator import NewsAggregator
from sentiment_analyzer import SentimentAnalyzer
from config import config


logger = logging.getLogger(__name__)




class FinancialDataOrchestrator:
   """Orchestrate data from multiple financial sources."""
  
   def __init__(self):
       """Initialize the orchestrator with all clients."""
       self.alpha_vantage = AlphaVantageClient(config.ALPHAVANTAGE_API_KEY)
       self.news_aggregator = NewsAggregator()
       self.sentiment_analyzer = SentimentAnalyzer()
  
   async def get_comprehensive_report(self, ticker: str) -> Dict[str, Any]:
       """
       Get comprehensive financial report for a ticker.
      
       Args:
           ticker: Stock ticker symbol (e.g., 'TSLA')
          
       Returns:
           Dictionary containing all financial data and sentiment
       """
       logger.info(f"Generating comprehensive report for {ticker}")
      
       try:
           # 1. Get basic stock info (just ticker and name)
           stock_info = {
               "ticker": ticker,
               "name": ticker  # Will be enhanced by Alpha Vantage data if available
           }
          
           # 2. Get news from Alpha Vantage
           av_news = self.alpha_vantage.get_news_sentiment(ticker, limit=10)
          
           # 3. Get aggregated news from news sources (WSJ, CNBC, BBC)
           aggregated_news = self.news_aggregator.aggregate_all_news(ticker, limit=5)
          
           # 4. Combine all news sources
           all_news = []
          
           # Add Alpha Vantage news
           for article in av_news.get("feed", []):
               all_news.append({
                   "title": article.get("title", ""),
                   "summary": article.get("summary", ""),
                   "link": article.get("url", ""),
                   "source": article.get("source", "Alpha Vantage"),
                   "published": article.get("time_published", ""),
               })
          
           # Add aggregated news from WSJ, CNBC, BBC
           all_news.extend(aggregated_news)
          
           # Remove duplicates based on title
           unique_news = []
           seen_titles = set()
           for article in all_news:
               title = article.get("title", "").lower()
               if title and title not in seen_titles:
                   seen_titles.add(title)
                   unique_news.append(article)
          
           # Sort by relevance and take top N
           final_news = unique_news[:config.MAX_NEWS_ITEMS]
          
           # 5. Analyze sentiment of all news
           sentiment_analysis = self.sentiment_analyzer.analyze_news_articles(final_news)
          
           # 6. Get Alpha Vantage sentiment (as secondary validation)
           av_sentiment = {
               "score": av_news.get("sentiment_score", 0.0),
               "label": av_news.get("sentiment_label", "Neutral"),
           }
          
           # 7. Compile the report
           report = {
               "ticker": ticker,
               "timestamp": datetime.now().isoformat(),
               "stock_info": stock_info,
               "news": final_news,
               "sentiment": {
                   "overall": sentiment_analysis["overall_sentiment"],
                   "score": sentiment_analysis["average_score"],
                   "bullish_count": sentiment_analysis["bullish_count"],
                   "bearish_count": sentiment_analysis["bearish_count"],
                   "neutral_count": sentiment_analysis["neutral_count"],
                   "alpha_vantage_sentiment": av_sentiment,
               },
               "total_news_count": len(final_news),
           }
          
           return report
          
       except Exception as e:
           logger.error(f"Error generating report for {ticker}: {e}")
           return {
               "ticker": ticker,
               "error": str(e),
               "timestamp": datetime.now().isoformat(),
           }
 
   def format_report_for_teams(self, report: Dict[str, Any]) -> str:
       """
       Format report for Microsoft Teams display.
      
       Args:
           report: Comprehensive report dictionary
          
       Returns:
           Formatted string for Teams
       """
       if "error" in report:
           return f"❌ **Error fetching data for {report['ticker']}**: {report['error']}"
      
       ticker = report["ticker"]
       stock_info = report["stock_info"]
       sentiment = report["sentiment"]
       news = report["news"]
      
       # Get sentiment emoji
       sentiment_emoji = self.sentiment_analyzer.get_sentiment_emoji(sentiment["overall"])
      
       # Build the message
       lines = [
           f"# 📊 Financial Report: {ticker}",
           f"**{stock_info.get('name', ticker)}**",
           "",
           "## 📰 Sentiment Analysis",
           f"**Overall Sentiment**: {sentiment['overall']} {sentiment_emoji}",
           f"- **Sentiment Score**: {sentiment['score']}",
           f"- **Bullish Articles**: {sentiment['bullish_count']} 📈",
           f"- **Bearish Articles**: {sentiment['bearish_count']} 📉",
           f"- **Neutral Articles**: {sentiment['neutral_count']} ➡️",
           f"- **Alpha Vantage Sentiment**: {sentiment['alpha_vantage_sentiment']['label']} ({sentiment['alpha_vantage_sentiment']['score']})",
           "",
           f"## 📢 Latest News ({len(news)} articles)",
           "",
       ]
      
       # Add news articles
       for i, article in enumerate(news[:10], 1):
           title = article.get("title", "No title")
           source = article.get("source", "Unknown")
           link = article.get("link", "")
          
           if link:
               lines.append(f"{i}. **[{title}]({link})**")
           else:
               lines.append(f"{i}. **{title}**")
          
           lines.append(f"   *Source: {source}*")
          
           # Add summary if available
           if article.get("summary"):
               summary = article["summary"][:150] + "..." if len(article["summary"]) > 150 else article["summary"]
               lines.append(f"   {summary}")
          
           lines.append("")
      
       lines.extend([
           "---",
           f"*Report generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
       ])
      
       return "\n".join(lines)
  
   def cleanup(self):
       """Clean up resources."""
       try:
           self.alpha_vantage.close()
           self.news_aggregator.close()
       except Exception as e:
           logger.error(f"Error during cleanup: {e}")