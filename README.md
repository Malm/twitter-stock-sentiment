# Twitter Stock Sentiment Analysis

Analyze Twitter/X sentiment for stocks using $cashtags. Track mentions, sentiment scores, influencer activity, trending discussions, **comment threads**, and **linked articles**.

## Features

- **📊 Mention Volume Tracking** - Count tweets and replies for any $TICKER
- **🎯 VADER Sentiment Analysis** - Bull/neutral/bear scoring using NLP (-1 to +1)
- **💬 Reply Analysis** - Fetch and analyze comment threads on popular tweets
- **🔗 Link Following** - Extract and analyze linked articles from financial news sites
- **👥 Influencer Detection** - Identify high-follower accounts (>10k) discussing the stock
- **🏷️ Trending Hashtags** - Associated tags and themes
- **⚠️ Crisis Detection** - Alert on spikes in negative sentiment (<-0.3)
- **📅 7-Day Trends** - Volume and sentiment changes over time

## Installation

### Prerequisites

1. **bird CLI** (Twitter/X data fetching)
```bash
brew install steipete/tap/bird
```

2. **Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Authenticate bird**
```bash
bird whoami  # Verify you're logged in
```

## Usage

### Basic Analysis

```bash
./analyze.sh AAPL
```

### Extended Analysis (30 days)

```bash
./analyze.sh TSLA --days 30
```

### Skip Reply Fetching (Faster)

```bash
./analyze.sh NVDA --no-replies
```

### Skip Link Analysis (Faster)

```bash
./analyze.sh MSFT --no-links
```

### Full Analysis (Default)

```bash
./analyze.sh PLTR  # Fetches tweets, replies, and analyzes linked articles
```

## Output Format

The tool generates a Markdown report with:

### 1. Overall Sentiment
- Score from -1 (bearish) to +1 (bullish)
- Visual indicator: 🟢 (bullish) / 🟡 (neutral) / 🔴 (bearish)

### 2. Mention Volume
- Total tweets and replies analyzed
- Bull/bear/neutral breakdown (%)

### 3. Daily Volume Trend
- Tweet counts per day (last 7 days)

### 4. Linked Article Analysis 🆕
- Fetches content from relevant URLs shared in tweets
- Analyzes sentiment of articles (news, earnings reports, analysis)
- Shows article preview and context
- Prioritizes financial news sites (Bloomberg, Reuters, WSJ, etc.)

### 5. Reply Sentiment 🆕
- Analyzes comment threads on popular tweets
- Compares reply sentiment vs. main tweet sentiment
- Identifies shifts in discussion tone

### 6. Top Influencers
- Accounts with >10k followers discussing the stock
- Their tweets and sentiment

### 7. Trending Hashtags
- Top 10 hashtags associated with the ticker
- Mention counts

### 8. Crisis Alerts
- Automatic warning when sentiment drops below -0.3
- Shows most bearish tweets/replies

## Example Output

```markdown
# 📈 Twitter Sentiment Report: $AAPL

**Generated:** 2026-02-02 18:35:00

## 🟢 Overall Sentiment: BULLISH

**Score:** 0.342 (range: -1 to +1)

## 📊 Mention Volume

- **Total analyzed:** 145 (100 tweets + 45 replies)
- **Bullish:** 87 (60.0%)
- **Bearish:** 23 (15.9%)
- **Neutral:** 35 (24.1%)

## 📅 Daily Volume

- 2026-02-02: 45 tweets
- 2026-02-01: 38 tweets
- 2026-01-31: 17 tweets

## 🔗 Linked Article Analysis (3 articles)

### 🟢 Article (sentiment: 0.521)
**Shared by:** @analyst_pro
**URL:** https://bloomberg.com/news/aapl-q1-beats-expectations
**Context:** "Apple crushes Q1 expectations! 🚀 $AAPL..."
**Preview:** Apple Inc. reported first-quarter earnings that exceeded analyst expectations, driven by strong iPhone sales in emerging markets...

## 💬 Reply Sentiment

🟢 **Average reply sentiment:** 0.298
Replies tend to be aligned compared to main tweets.

## 👥 Top Influencers (12 accounts >10k followers)

### 🟢 @tech_analyst (156,234 followers)
> Apple's ecosystem lock-in continues to drive revenue. Q1 results show services growth accelerating. $AAPL remains a strong buy...

## 🏷️ Trending Hashtags

- **#AAPL** (67 mentions)
- **#Apple** (34 mentions)
- **#TechStocks** (23 mentions)
```

## How It Works

### 1. Tweet Fetching (`analyze.sh`)
- Uses bird CLI to search for $TICKER
- Fetches up to 100 tweets
- Optionally fetches replies to top 10 most-engaged tweets
- Rate-limited to avoid API throttling

### 2. Sentiment Analysis (`sentiment.py`)
- VADER (Valence Aware Dictionary and sEntiment Reasoner)
- Compound score: -1 (most negative) to +1 (most positive)
- Analyzes both tweet text and reply threads

### 3. Link Analysis (`sentiment.py`)
- Extracts URLs from tweets
- Filters for relevant financial news sites
- Fetches article content using curl
- Strips HTML and analyzes text sentiment
- Limits to top 10 most relevant articles

### 4. Report Generation
- Markdown format for easy reading
- Emoji indicators for quick scanning
- Sorted by relevance (influencers by followers, articles by sentiment)

## Configuration

### Adjusting Tweet Count

Edit `NUM_TWEETS` in `analyze.sh`:
```bash
NUM_TWEETS=200  # Fetch more tweets (default: 100)
```

### Reply Fetch Limit

Edit reply count in analyze.sh:
```bash
bird replies "$TWEET_ID" -n 50 --json  # Fetch more replies per tweet (default: 20)
```

### Link Analysis Settings

Edit `sentiment.py` to customize:
- `relevant_domains`: Add/remove news sites
- `skip_domains`: Exclude specific domains
- Link fetch timeout and content length limits

## Technical Stack

- **bird CLI** - Twitter/X data access (cookie-based auth)
- **jq** - JSON parsing in bash
- **VADER** - Sentiment analysis (no API key needed)
- **curl** - HTTP fetching for link analysis
- **Python 3** - NLP processing and aggregation
- **Bash** - Orchestration and workflow

## Limitations

- **Rate Limits:** Bird CLI respects Twitter's unofficial rate limits. Fetching replies adds ~2 seconds per tweet.
- **Reply Accuracy:** Not all replies may be captured (depends on bird CLI pagination)
- **Link Content:** Only public URLs accessible without login. Paywalled content (WSJ, FT) may be limited.
- **Sentiment Context:** VADER is good for general sentiment but may miss sarcasm/irony in financial discourse.

## Troubleshooting

### "bird CLI not found"
```bash
brew install steipete/tap/bird
bird check  # Verify installation
```

### "Failed to fetch tweets"
```bash
bird whoami  # Check if authenticated
bird check   # Verify cookie source
```

### "No replies fetched"
- Some tweets may have no replies
- Rate limiting may prevent fetching all replies
- Use `--no-replies` flag to skip

### "Link analysis failed"
- Ensure `curl` is installed
- Some sites block automated requests
- Use `--no-links` flag to skip

## Advanced Usage

### Combine with Stock Analysis Pipeline

```bash
# Generate sentiment report
./analyze.sh TSLA > /tmp/tsla_sentiment.md

# Use output in Notion stock analysis
# (Integrate with your existing stock analysis workflow)
```

### Cron Job for Daily Monitoring

```bash
# Add to crontab for daily 9 AM analysis
0 9 * * * cd /path/to/twitter-stock-sentiment && ./analyze.sh AAPL >> /tmp/aapl_daily.log 2>&1
```

## License

MIT License - See LICENSE file

## Author

Erik Malm ([@Malm](https://github.com/Malm))

## Contributing

Pull requests welcome! Areas for improvement:
- Additional NLP models (FinBERT, etc.)
- More sophisticated link relevance scoring
- Visualization (charts, graphs)
- Real-time streaming analysis
- Multi-language support
