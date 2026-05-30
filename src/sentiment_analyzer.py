"""
Sentiment analysis module for financial news.
"""
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
from typing import Dict, List, Any
import logging


logger = logging.getLogger(__name__)




class SentimentAnalyzer:
   """Analyze sentiment of financial news."""
  
   def __init__(self):
       """Initialize sentiment analyzer."""
       self.vader = SentimentIntensityAnalyzer()
  
   def analyze_text(self, text: str) -> Dict[str, Any]:
       """
       Analyze sentiment of a single text.
      
       Args:
           text: Text to analyze
          
       Returns:
           Dictionary containing sentiment scores and classification
       """
       if not text:
           return {
               "vader_score": 0.0,
               "textblob_score": 0.0,
               "combined_score": 0.0,
               "sentiment": "Neutral",
           }
      
       # VADER sentiment (good for social media and news)
       vader_scores = self.vader.polarity_scores(text)
       vader_compound = vader_scores['compound']
      
       # TextBlob sentiment
       try:
           blob = TextBlob(text)
           textblob_score = blob.sentiment.polarity
       except Exception as e:
           logger.warning(f"TextBlob analysis failed: {e}")
           textblob_score = 0.0
      
       # Combined score (weighted average)
       combined_score = (vader_compound * 0.6) + (textblob_score * 0.4)
      
       # Classify sentiment
       if combined_score > 0.15:
           sentiment = "Bullish"
       elif combined_score < -0.15:
           sentiment = "Bearish"
       else:
           sentiment = "Neutral"
      
       return {
           "vader_score": round(vader_compound, 4),
           "textblob_score": round(textblob_score, 4),
           "combined_score": round(combined_score, 4),
           "sentiment": sentiment,
           "confidence": abs(combined_score),
       }
  
   def analyze_news_articles(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
       """
       Analyze sentiment across multiple news articles.
      
       Args:
           articles: List of news articles with 'title' and optionally 'summary'
          
       Returns:
           Dictionary with aggregated sentiment analysis
       """
       if not articles:
           return {
               "overall_sentiment": "Neutral",
               "average_score": 0.0,
               "bullish_count": 0,
               "bearish_count": 0,
               "neutral_count": 0,
               "article_sentiments": [],
           }
      
       article_sentiments = []
       scores = []
       sentiment_counts = {"Bullish": 0, "Bearish": 0, "Neutral": 0}
      
       for article in articles:
           # Combine title and summary for analysis
           text = article.get("title", "")
           if "summary" in article:
               text += " " + article.get("summary", "")
          
           sentiment = self.analyze_text(text)
           sentiment["article_title"] = article.get("title", "")
           sentiment["source"] = article.get("source", "Unknown")
          
           article_sentiments.append(sentiment)
           scores.append(sentiment["combined_score"])
           sentiment_counts[sentiment["sentiment"]] += 1
      
       # Calculate overall sentiment
       avg_score = sum(scores) / len(scores) if scores else 0.0
      
       if avg_score > 0.15:
           overall_sentiment = "Bullish"
       elif avg_score < -0.15:
           overall_sentiment = "Bearish"
       else:
           overall_sentiment = "Neutral"
      
       return {
           "overall_sentiment": overall_sentiment,
           "average_score": round(avg_score, 4),
           "bullish_count": sentiment_counts["Bullish"],
           "bearish_count": sentiment_counts["Bearish"],
           "neutral_count": sentiment_counts["Neutral"],
           "total_articles": len(articles),
           "article_sentiments": article_sentiments,
       }
  
   def get_sentiment_emoji(self, sentiment: str) -> str:
       """
       Get emoji representation of sentiment.
      
       Args:
           sentiment: Sentiment label (Bullish, Bearish, Neutral)
          
       Returns:
           Emoji string
       """
       emoji_map = {
           "Bullish": "📈 🟢",
           "Bearish": "📉 🔴",
           "Neutral": "➡️ 🟡",
       }
       return emoji_map.get(sentiment, "➡️")