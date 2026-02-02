# 🐦 Twitter Stock Sentiment

Analyze Twitter/X sentiment for stocks using $cashtags. Track mentions, sentiment scores, influencer activity, and trending discussions for any ticker.

## 🚀 Features

- **📊 Mention Volume:** Track tweet counts for any $TICKER
- **🎯 Sentiment Analysis:** Bull/neutral/bear scoring using VADER NLP
- **👥 Influencer Tracking:** Identify high-follower accounts discussing the stock
- **🏷️ Trending Hashtags:** Associated tags and themes
- **⚠️ Crisis Detection:** Automatic alerts for negative sentiment spikes
- **📅 7-day Trends:** Volume and sentiment changes over time

## 📦 Installation

### 1. Install bird CLI

```bash
brew install steipete/tap/bird
```

### 2. Authenticate with Twitter/X

```bash
bird auth
```

### 3. Clone this repository

```bash
cd ~/clawd/skills  # or your skills directory
git clone https://github.com/Malm/twitter-stock-sentiment.git
cd twitter-stock-sentiment
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

## 🎯 Usage

### Basic Analysis

```bash
./analyze.sh AAPL
```

### Custom Time Window

```bash
./analyze.sh TSLA --days 30
```

### Examples

```bash
# Analyze Apple stock sentiment
./analyze.sh AAPL

# Analyze Tesla with 14-day window
./analyze.sh TSLA --days 14

# Analyze GameStop
./analyze.sh GME
```

## 📄 Output Format

The script generates a Markdown report with:

- **Overall Sentiment Score** (-1 to +1)
- **Mention Volume** with bull/bear/neutral breakdown
- **Daily Volume Trend** for the past 7 days
- **Top Influencer Tweets** (accounts with >10k followers)
- **Trending Hashtags** associated with the ticker
- **Crisis Alerts** for significant negative sentiment

### Sample Output

```markdown
# 📈 Twitter Sentiment Report: $AAPL

**Generated:** 2024-01-15 10:30:45

## 🟢 Overall Sentiment: BULLISH

**Score:** 0.234 (range: -1 to +1)

## 📊 Mention Volume

- **Total tweets:** 87
- **Bullish:** 52 (59.8%)
- **Bearish:** 18 (20.7%)
- **Neutral:** 17 (19.5%)

## 📅 Daily Volume

- 2024-01-15: 23 tweets
- 2024-01-14: 31 tweets
- 2024-01-13: 18 tweets

## 👥 Top Influencers (12 accounts >10k followers)

### 🟢 @traderguru (145,230 followers)
> $AAPL looking strong ahead of earnings. Vision Pro launch momentum building...
```

## 🛠️ How It Works

1. **Fetch Tweets:** `analyze.sh` uses bird CLI to search for `$TICKER` mentions
2. **Parse Data:** Extracts tweet text, author info, timestamps, and metadata
3. **Sentiment Analysis:** `sentiment.py` uses VADER to score each tweet (-1 to +1)
4. **Aggregate Metrics:** Calculates averages, trends, and identifies influencers
5. **Generate Report:** Outputs formatted Markdown with insights

## 🔧 Configuration

Edit `analyze.sh` to customize:

```bash
NUM_TWEETS=100    # Number of tweets to fetch (default: 100)
DAYS=7            # Time window in days (default: 7)
```

Edit `sentiment.py` to adjust:

- Influencer threshold (default: 10,000 followers)
- Sentiment thresholds (bullish: >0.05, bearish: <-0.05)
- Crisis detection threshold (default: <-0.3)

## 📚 Requirements

- **bird CLI** - Twitter/X command-line interface
- **Python 3.7+** - For sentiment analysis
- **vaderSentiment** - VADER sentiment analyzer (installed via requirements.txt)
- **jq** - JSON parsing (usually pre-installed on macOS)

## 🤝 Contributing

Contributions welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Credits

- Built by [Erik Malm](https://github.com/Malm)
- Uses [bird CLI](https://github.com/steipete/bird) by Peter Steinberger
- Sentiment analysis powered by [VADER](https://github.com/cjhutto/vaderSentiment)

## ⚠️ Disclaimer

This tool is for informational purposes only. Not financial advice. Always do your own research before making investment decisions.

---

**Made with ❤️ for the Clawdbot agent framework**
