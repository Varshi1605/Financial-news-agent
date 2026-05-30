#!/usr/bin/env python3
"""
Naradha CLI — Financial news aggregator entry point.


Usage:
   python naradha_cli.py TSLA
   python naradha_cli.py TSLA --json
   python naradha_cli.py TSLA --limit 15
"""
import argparse
import asyncio
import json
import sys
import os


# Ensure src/ is importable from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


from orchestrator import FinancialDataOrchestrator




def parse_args() -> argparse.Namespace:
   parser = argparse.ArgumentParser(
       description="Naradha: Aggregate financial news for a stock ticker"
   )
   parser.add_argument(
       "ticker",
       type=str,
       help="Stock ticker symbol, e.g. TSLA, AAPL, MSFT",
   )
   parser.add_argument(
       "--json",
       action="store_true",
       help="Output raw JSON instead of formatted text",
   )
   parser.add_argument(
       "--limit",
       type=int,
       default=10,
       help="Maximum number of news articles to return (default: 10)",
   )
   return parser.parse_args()




async def run(ticker: str, output_json: bool, limit: int) -> None:
   av_key = os.getenv("ALPHAVANTAGE_API_KEY", "").strip()
   if not av_key:
       print(
           "ℹ️  No ALPHAVANTAGE_API_KEY set — fetching from BBC, CNBC, and WSJ only.\n"
           "   Add a free key at https://www.alphavantage.co/support/#api-key for more sources.\n"
       )


   orchestrator = FinancialDataOrchestrator()
   try:
       report = await orchestrator.get_comprehensive_report(ticker.upper())
       report["news"] = report.get("news", [])[:limit]


       if output_json:
           print(json.dumps(report, indent=2, default=str))
       else:
           print(orchestrator.format_report_for_teams(report))
   finally:
       orchestrator.cleanup()




def main() -> None:
   args = parse_args()
   asyncio.run(run(args.ticker, args.json, args.limit))




if __name__ == "__main__":
   main()