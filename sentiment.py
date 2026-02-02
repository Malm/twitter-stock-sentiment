#!/usr/bin/env python3
"""
Twitter Stock Sentiment Analyzer
Analyzes sentiment from bird CLI JSON output using VADER
"""

import json
import sys
from collections import defaultdict, Counter
from datetime import datetime
import re

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
except ImportError:
    print("❌ VADER not installed. Run: pip install vaderSentiment")
    sys.exit(1)


def extract_hashtags(text):
    """Extract hashtags from tweet text"""
    return re.findall(r'#(\w+)', text)


def analyze_tweets(tweets_file, ticker):
    """Analyze sentiment from tweets JSON file"""
    
    with open(tweets_file, 'r') as f:
        tweets = json.load(f)
    
    if not tweets:
        print(f"No tweets to analyze for ${ticker}")
        return
    
    analyzer = SentimentIntensityAnalyzer()
    
    results = {
        'ticker': ticker,
        'total_tweets': len(tweets),
        'sentiments': [],
        'influencers': [],
        'hashtags': [],
        'daily_volume': defaultdict(int),
    }
    
    all_hashtags = []
    
    for tweet in tweets:
        # Extract tweet data (bird CLI format)
        text = tweet.get('text', '')
        author = tweet.get('author', {})
        username = author.get('username', 'unknown')
        followers = author.get('public_metrics', {}).get('followers_count', 0)
        created_at = tweet.get('created_at', '')
        
        # Sentiment analysis
        sentiment = analyzer.polarity_scores(text)
        compound = sentiment['compound']
        
        results['sentiments'].append({
            'text': text,
            'compound': compound,
            'username': username,
            'followers': followers,
            'created_at': created_at
        })
        
        # Track influencers (>10k followers)
        if followers > 10000:
            results['influencers'].append({
                'username': username,
                'followers': followers,
                'text': text,
                'sentiment': compound
            })
        
        # Extract hashtags
        hashtags = extract_hashtags(text)
        all_hashtags.extend(hashtags)
        
        # Track daily volume
        if created_at:
            try:
                date = created_at.split('T')[0]
                results['daily_volume'][date] += 1
            except:
                pass
    
    # Aggregate sentiment scores
    compounds = [s['compound'] for s in results['sentiments']]
    avg_sentiment = sum(compounds) / len(compounds) if compounds else 0
    
    bull_count = sum(1 for c in compounds if c > 0.05)
    bear_count = sum(1 for c in compounds if c < -0.05)
    neutral_count = len(compounds) - bull_count - bear_count
    
    # Top hashtags
    hashtag_counts = Counter(all_hashtags)
    top_hashtags = hashtag_counts.most_common(10)
    
    # Sort influencers by followers
    results['influencers'].sort(key=lambda x: x['followers'], reverse=True)
    
    # Generate report
    generate_report(ticker, results, avg_sentiment, bull_count, bear_count, neutral_count, top_hashtags)


def generate_report(ticker, results, avg_sentiment, bull_count, bear_count, neutral_count, top_hashtags):
    """Generate markdown report"""
    
    print(f"\n# 📈 Twitter Sentiment Report: ${ticker}\n")
    print(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Sentiment Score
    emoji = "🟢" if avg_sentiment > 0.05 else "🔴" if avg_sentiment < -0.05 else "🟡"
    sentiment_label = "BULLISH" if avg_sentiment > 0.05 else "BEARISH" if avg_sentiment < -0.05 else "NEUTRAL"
    
    print(f"## {emoji} Overall Sentiment: {sentiment_label}\n")
    print(f"**Score:** {avg_sentiment:.3f} (range: -1 to +1)\n")
    
    # Mention Volume
    print(f"## 📊 Mention Volume\n")
    print(f"- **Total tweets:** {results['total_tweets']}")
    print(f"- **Bullish:** {bull_count} ({bull_count/results['total_tweets']*100:.1f}%)")
    print(f"- **Bearish:** {bear_count} ({bear_count/results['total_tweets']*100:.1f}%)")
    print(f"- **Neutral:** {neutral_count} ({neutral_count/results['total_tweets']*100:.1f}%)\n")
    
    # Daily Volume Trend
    if results['daily_volume']:
        print(f"## 📅 Daily Volume\n")
        for date in sorted(results['daily_volume'].keys(), reverse=True)[:7]:
            count = results['daily_volume'][date]
            print(f"- {date}: {count} tweets")
        print()
    
    # Influencer Activity
    if results['influencers']:
        print(f"## 👥 Top Influencers ({len(results['influencers'])} accounts >10k followers)\n")
        for inf in results['influencers'][:5]:
            sentiment_emoji = "🟢" if inf['sentiment'] > 0.05 else "🔴" if inf['sentiment'] < -0.05 else "🟡"
            print(f"### {sentiment_emoji} @{inf['username']} ({inf['followers']:,} followers)")
            print(f"> {inf['text'][:200]}{'...' if len(inf['text']) > 200 else ''}\n")
    
    # Trending Hashtags
    if top_hashtags:
        print(f"## 🏷️ Trending Hashtags\n")
        for tag, count in top_hashtags:
            print(f"- **#{tag}** ({count} mentions)")
        print()
    
    # Crisis Detection
    if avg_sentiment < -0.3:
        print(f"## ⚠️ Crisis Alert\n")
        print(f"**High negative sentiment detected!** Average score: {avg_sentiment:.3f}\n")
        print("Recent bearish tweets:\n")
        bearish = sorted(results['sentiments'], key=lambda x: x['compound'])[:3]
        for tweet in bearish:
            print(f"- @{tweet['username']}: {tweet['text'][:150]}...\n")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: sentiment.py <tweets.json> <TICKER>")
        sys.exit(1)
    
    tweets_file = sys.argv[1]
    ticker = sys.argv[2]
    
    analyze_tweets(tweets_file, ticker)
