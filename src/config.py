"""
Configuration manager for the Financial News Agent.
"""
import os
from dotenv import load_dotenv


# Load environment variables
load_dotenv()




class Config:
   """Application configuration."""
  
   # API Keys
   ALPHAVANTAGE_API_KEY: str = os.getenv("ALPHAVANTAGE_API_KEY", "")
  
   # Application Settings
   LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
   MAX_NEWS_ITEMS: int = int(os.getenv("MAX_NEWS_ITEMS", "10"))
   SENTIMENT_THRESHOLD: float = float(os.getenv("SENTIMENT_THRESHOLD", "0.05"))
  
   # News Sources (WSJ, CNBC, BBC)
   NEWS_SOURCES = {
       "wsj": "https://www.wsj.com/",
       "cnbc": "https://www.cnbc.com/",
       "bbc": "https://www.bbc.com/news/business",
   }
  
   @classmethod
   def validate(cls) -> bool:
       """Validate required configuration."""
       return True




config = Config()