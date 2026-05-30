"""
MCP Tools wrapper for Alpha Vantage integration.
This module provides direct API calls since MCP tools are only available in Copilot context.
"""
import json
import logging
import requests
from typing import Dict, Any, Optional


logger = logging.getLogger(__name__)


# Disable SSL warnings for now
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)




def call_alpha_vantage_api(function: str, **params) -> Optional[Dict[str, Any]]:
   """
   Call Alpha Vantage API directly.
  
   Args:
       function: API function name
       **params: Additional parameters
      
   Returns:
       Parsed result from Alpha Vantage API or None on error
   """
   try:
       from config import config
      
       base_url = "https://www.alphavantage.co/query"
       params["function"] = function
       params["apikey"] = config.ALPHAVANTAGE_API_KEY
      
       # Make request without SSL verification as workaround
       response = requests.get(base_url, params=params, timeout=10, verify=False)
       response.raise_for_status()
      
       return response.json()
      
   except Exception as e:
       logger.error(f"Error calling Alpha Vantage API {function}: {e}")
       return None




def call_alpha_vantage_mcp(tool_name: str, arguments: Dict[str, str]) -> Optional[Dict[str, Any]]:
   """
   Call Alpha Vantage API (fallback from MCP).
  
   Args:
       tool_name: Name of the Alpha Vantage API function
       arguments: Dictionary of arguments for the API call
      
   Returns:
       Parsed result from Alpha Vantage API or None on error
   """
   return call_alpha_vantage_api(tool_name, **arguments)




def get_news_sentiment(ticker: str, limit: int = 10) -> Dict[str, Any]:
   """
   Get news sentiment for a ticker.
  
   Args:
       ticker: Stock ticker symbol
       limit: Maximum number of articles
      
   Returns:
       Dictionary with news and sentiment data
   """
   result = call_alpha_vantage_mcp(
       tool_name="NEWS_SENTIMENT",
       arguments={"tickers": ticker, "limit": str(limit)}
   )
  
   if result and "feed" in result:
       return result
  
   return {"feed": [], "sentiment_score": 0.0, "sentiment_label": "Neutral"}




def get_global_quote(ticker: str) -> Dict[str, Any]:
   """
   Get real-time quote for a ticker.
  
   Args:
       ticker: Stock ticker symbol
      
   Returns:
       Dictionary with quote data
   """
   result = call_alpha_vantage_mcp(
       tool_name="GLOBAL_QUOTE",
       arguments={"symbol": ticker}
   )
  
   return result if result else {}




def get_company_overview(ticker: str) -> Dict[str, Any]:
   """
   Get company overview information.
  
   Args:
       ticker: Stock ticker symbol
      
   Returns:
       Dictionary with company information
   """
   result = call_alpha_vantage_mcp(
       tool_name="COMPANY_OVERVIEW",
       arguments={"symbol": ticker}
   )
  
   return result if result else {}