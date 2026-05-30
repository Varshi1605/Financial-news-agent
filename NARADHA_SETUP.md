#Naradha — Financial News Agent Setup


> **Naradha** (नारद) is named after the divine herald of Hindu mythology — a messenger who carries
> news across worlds. This agent aggregates real-time financial news and sentiment for any stock
> ticker directly into your VS Code Copilot chat.


---


## What it does


When you type `@Naradha TSLA` in GitHub Copilot Chat, the agent:


1. Scrapes headlines from **BBC Business**, **CNBC**, and **WSJ** free RSS feeds (no API key needed)
2. Optionally fetches additional articles from **Alpha Vantage** if an API key is configured
3. Runs **VADER + TextBlob sentiment analysis** on every article
4. Returns a formatted report with clickable headlines and a Bullish/Bearish/Neutral summary


> **No API key?** Naradha still works — it falls back to BBC, CNBC, and WSJ only. But for better results please use Alphavantage API Key.


---


## Prerequisites


| Requirement | Version |
|-------------|---------|
| Python | ≥ 3.10 |
| pip | ≥ 23 |
| VS Code | ≥ 1.99 |
| GitHub Copilot extension | Latest |


---


## Quick Start (3 minutes)


> **No manual setup needed!** Naradha automatically creates the Python virtual environment and installs dependencies on first run. Just open the project and start using `@Naradha`.


### Step 1 — Open the project in VS Code


```bash
git clone <your-repo-url>
cd financial-news-agent
code .
```


Or open an existing folder:


```bash
code /path/to/financial-news-agent
```


---


### Step 2 — Configure Alpha Vantage API key (Optional)


Open or create a `.env` file in the **project root** (same folder as `naradha_cli.py`):


```dotenv
# Alpha Vantage — Recommended (leave blank to use RSS feeds only)
ALPHAVANTAGE_API_KEY=


# Tuning for sentiment Analysis — defaults are fine, change if needed
MAX_NEWS_ITEMS=10
SENTIMENT_THRESHOLD=0.05
LOG_LEVEL=INFO
```


**To add a value**, replace the part after `=` with your key — no quotes needed:


```dotenv
ALPHAVANTAGE_API_KEY=ABC123XYZ
```


#### Getting a free Alpha Vantage API key


1. Visit <https://www.alphavantage.co/support/#api-key>
2. Enter your email — key is shown immediately, no credit card needed
3. Paste it after `ALPHAVANTAGE_API_KEY=` in `.env` and save


> **Free tier limits**: 25 requests/day, 5 requests/minute. 
> **Without a key?** Naradha still works using BBC, CNBC, and WSJ RSS feeds only.


---


### Step 3 — Start using Naradha


**The agent automatically sets up the Python environment on first run** — no manual `pip install` or virtual environment creation needed.


In the Copilot Chat panel, type:


```
@Naradha TSLA
@Naradha what's happening with Apple?
@Naradha NVDA --limit 15
```


Or use the agent picker (the `@` icon in chat) and search for **Naradha**.


On the first run, you'll see:
- Virtual environment creation (if needed)
- Dependency installation
- Then your news report


Subsequent runs are instant.


---


## How it works


When you use `@Naradha`:


1. **Auto-setup**: Checks for `.venv` and dependencies, installs if missing
2. **News aggregation**: Scrapes BBC, CNBC, WSJ + Alpha Vantage (if configured)
3. **Sentiment analysis**: Runs VADER + TextBlob on every headline
4. **Report formatting**: Returns clickable links with Bullish/Bearish/Neutral summary


---


## Advanced: Using the CLI directly


For development or debugging outside the agent:


```bash
# Create virtual environment manually
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows


# Install dependencies
pip install -r requirements.txt


# Run CLI
python naradha_cli.py TSLA
```


Key packages installed:


| Package | Purpose |
|---------|---------|
| `requests` | HTTP calls to Alpha Vantage |
| `feedparser` | Parses RSS feeds (BBC, CNBC) |
| `beautifulsoup4` | HTML scraping fallback |
| `vaderSentiment` | Sentiment scoring |
| `textblob` | Secondary sentiment analysis |
| `python-dotenv` | Loads `.env` config |


### CLI examples


### CLI examples


```bash
python naradha_cli.py TSLA
```


Expected output (truncated):


```
# 📊 Financial Report: TSLA
**TSLA**


## 📰 Sentiment Analysis
**Overall Sentiment**: Bullish 📈
...


## 📢 Latest News (10 articles)
1. **[Tesla Q2 deliveries beat estimates](https://...)**
  *Source: Alpha Vantage*
  Tesla delivered...
```


Other useful flags:


```bash
python naradha_cli.py AAPL --limit 5      # fewer articles
python naradha_cli.py MSFT --json         # raw JSON output
```


---


## Project structure


```
financial-news-agent/
├── .env                          # Your secrets (never commit this)
├── .github/
│   └── agents/
│       └── naradha.agent.md      # VS Code custom agent definition
├── naradha_cli.py                # CLI entry point called by the agent
├── requirements.txt
└── src/
   ├── alpha_vantage_client.py   # Alpha Vantage API integration
   ├── config.py                 # Loads .env settings
   ├── mcp_tools.py              # API wrappers
   ├── news_aggregator.py        # BBC / CNBC / WSJ RSS scrapers
   ├── orchestrator.py           # Coordinates all sources + sentiment
   ├── sentiment_analyzer.py     # VADER + TextBlob analysis
   └── ssl_config.py             # SSL workarounds
```


---


## Troubleshooting


| Symptom | Fix |
|---------|-----|
| `No ALPHAVANTAGE_API_KEY set` notice | Normal — Naradha works via RSS feeds. Add a key to `.env` for more ticker-specific sources. |
| Agent not showing in Copilot Chat | Ensure the workspace has `.github/agents/naradha.agent.md` and Copilot extension is signed in |
| `@Naradha` not responding | Reload VS Code window (`Cmd+Shift+P → Developer: Reload Window`) |
| First run takes time | The agent is auto-creating `.venv` and installing dependencies — this only happens once |
| `No articles returned for TICKER` | Check ticker is valid; some free-tier tickers may be restricted on Alpha Vantage |
| `ModuleNotFoundError` (CLI only) | Agent handles this automatically; for manual CLI use, run `pip install -r requirements.txt` |
| `SSL verification errors` | Expected — `ssl_config.py` disables SSL checks as a workaround for corporate proxies |


---


## Security notes


- `.env` is **not committed** — add it to `.gitignore`
- The `ssl_config.py` disables SSL verification; this is a development workaround. For production, configure proper certificates instead.
- Alpha Vantage API key is loaded via `python-dotenv`, never hard-coded


---


## Deploying to a new machine


### Quick setup (agent users)


```bash
# 1. Clone and open in VS Code
git clone <repo>
cd financial-news-agent
code .


# 2. Add your Alpha Vantage API key to .env (optional)
# Create .env file and add: ALPHAVANTAGE_API_KEY=your_key_here


# 3. Use the agent — environment auto-configures on first run
@Naradha TSLA
```


### Manual setup (CLI/development)


```bash
# 1. Clone
git clone <repo>
cd financial-news-agent


# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows


# 3. Install dependencies
pip install -r requirements.txt


# 4. Configure .env (optional)
# Create .env file and add: ALPHAVANTAGE_API_KEY=your_key_here


# 5. Test CLI
python naradha_cli.py TSLA


# 6. Open in VS Code — agent activates automatically
code .
```
