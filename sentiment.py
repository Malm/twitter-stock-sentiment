#!/usr/bin/env python3
"""
Twitter Stock Sentiment Analyzer
Analyzes sentiment from bird CLI JSON output using VADER
Includes reply analysis and link following
"""

import json
import sys
import argparse
from collections import defaultdict, Counter
from datetime import datetime
import re
import subprocess

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
except ImportError:
    print("❌ VADER not installed. Run: pip install vaderSentiment")
    sys.exit(1)


def extract_hashtags(text):
    """Extract hashtags from tweet text"""
    return re.findall(r'#(\w+)', text)


def extract_urls(text):
    """Extract URLs from tweet text"""
    url_pattern = r'https?://[^\s]+'
    return re.findall(url_pattern, text)


def fetch_url_content(url):
    """Fetch URL content using Clawdbot's web_fetch equivalent (curl + simple extraction)"""
    try:
        # Use curl to fetch the page
        result = subprocess.run(
            ['curl', '-s', '-L', '--max-time', '10', url],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        if result.returncode != 0:
            return None
        
        content = result.stdout
        
        # Simple text extraction (remove HTML tags)
        text = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<[^>]+>', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text[:5000]  # Limit to first 5000 chars
        
    except Exception as e:
        return None


def is_relevant_link(url, ticker):
    """Determine if a URL is relevant for analysis"""
    # Skip common irrelevant domains
    skip_domains = ['twitter.com', 't.co', 'youtube.com', 'youtu.be', 'instagram.com', 'tiktok.com']
    
    for domain in skip_domains:
        if domain in url.lower():
            return False
    
    # Prioritize financial news sites
    relevant_domains = [
        'bloomberg.com', 'reuters.com', 'wsj.com', 'ft.com', 
        'cnbc.com', 'marketwatch.com', 'seekingalpha.com',
        'fool.com', 'barrons.com', 'investing.com',
        'finance.yahoo.com', 'forbes.com'
    ]
    
    for domain in relevant_domains:
        if domain in url.lower():
            return True
    
    # Check if ticker mentioned in URL
    if ticker.lower() in url.lower():
        return True
    
    # Default: consider relevant if it's a news article (contains common patterns)
    if any(pattern in url.lower() for pattern in ['/news/', '/article/', '/story/', '/post/']):
        return True
    
    return False


def analyze_tweets(tweets_file, ticker, replies_file=None, follow_links=False):
    """Analyze sentiment from tweets JSON file"""
    
    with open(tweets_file, 'r') as f:
        tweets = json.load(f)
    
    if not tweets:
        print(f"No tweets to analyze for ${ticker}")
        return
    
    # Load replies if provided
    replies = []
    if replies_file:
        try:
            with open(replies_file, 'r') as f:
                replies = json.load(f)
        except:
            pass
    
    analyzer = SentimentIntensityAnalyzer()
    
    results = {
        'ticker': ticker,
        'total_tweets': len(tweets),
        'total_replies': len(replies),
        'sentiments': [],
        'reply_sentiments': [],
        'influencers': [],
        'hashtags': [],
        'daily_volume': defaultdict(int),
        'link_analysis': [],
    }
    
    all_hashtags = []
    all_urls = []
    
    # Analyze main tweets
    for tweet in tweets:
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
            'created_at': created_at,
            'type': 'tweet'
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
        
        # Extract URLs
        urls = extract_urls(text)
        all_urls.extend([(url, username, text[:100]) for url in urls])
        
        # Track daily volume
        if created_at:
            try:
                date = created_at.split('T')[0]
                results['daily_volume'][date] += 1
            except:
                pass
    
    # Analyze replies
    for reply in replies:
        text = reply.get('text', '')
        author = reply.get('author', {})
        username = author.get('username', 'unknown')
        
        sentiment = analyzer.polarity_scores(text)
        compound = sentiment['compound']
        
        results['reply_sentiments'].append({
            'text': text,
            'compound': compound,
            'username': username,
            'type': 'reply'
        })
        
        # Extract hashtags from replies too
        hashtags = extract_hashtags(text)
        all_hashtags.extend(hashtags)
    
    # Follow relevant links if enabled
    if follow_links and all_urls:
        print(f"\n🔗 Analyzing {len(all_urls)} linked articles...")
        
        analyzed_count = 0
        for url, username, tweet_preview in all_urls[:10]:  # Limit to top 10 links
            if is_relevant_link(url, ticker):
                print(f"  📄 Fetching: {url[:60]}...")
                content = fetch_url_content(url)
                
                if content:
                    # Analyze content sentiment
                    sentiment = analyzer.polarity_scores(content)
                    compound = sentiment['compound']
                    
                    results['link_analysis'].append({
                        'url': url,
                        'shared_by': username,
                        'tweet_preview': tweet_preview,
                        'sentiment': compound,
                        'preview': content[:300]
                    })
                    
                    analyzed_count += 1
        
        print(f"  ✅ Analyzed {analyzed_count} relevant articles")
    
    # Aggregate sentiment scores (tweets + replies)
    all_sentiments = results['sentiments'] + results['reply_sentiments']
    compounds = [s['compound'] for s in all_sentiments]
    avg_sentiment = sum(compounds) / len(compounds) if compounds else 0
    
    bull_count = sum(1 for c in compounds if c > 0.05)
    bear_count = sum(1 for c in compounds if c < -0.05)
    neutral_count = len(compounds) - bull_count - bear_count
    
    # Top hashtags
    hashtag_counts = Counter(all_hashtags)
    top_hashtags = hashtag_counts.most_common(10)
    
    # Sort influencers by followers
    results['influencers'].sort(key=lambda x: x['followers'], reverse=True)
    
    # Sort link analysis by sentiment (most negative first for crisis detection)
    results['link_analysis'].sort(key=lambda x: x['sentiment'])
    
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
    total_analyzed = results['total_tweets'] + results['total_replies']
    print(f"## 📊 Mention Volume\n")
    print(f"- **Total analyzed:** {total_analyzed} ({results['total_tweets']} tweets + {results['total_replies']} replies)")
    print(f"- **Bullish:** {bull_count} ({bull_count/total_analyzed*100:.1f}%)")
    print(f"- **Bearish:** {bear_count} ({bear_count/total_analyzed*100:.1f}%)")
    print(f"- **Neutral:** {neutral_count} ({neutral_count/total_analyzed*100:.1f}%)\n")
    
    # Daily Volume Trend
    if results['daily_volume']:
        print(f"## 📅 Daily Volume\n")
        for date in sorted(results['daily_volume'].keys(), reverse=True)[:7]:
            count = results['daily_volume'][date]
            print(f"- {date}: {count} tweets")
        print()
    
    # Link Analysis
    if results['link_analysis']:
        print(f"## 🔗 Linked Article Analysis ({len(results['link_analysis'])} articles)\n")
        
        for article in results['link_analysis'][:5]:
            sentiment_emoji = "🟢" if article['sentiment'] > 0.05 else "🔴" if article['sentiment'] < -0.05 else "🟡"
            print(f"### {sentiment_emoji} Article (sentiment: {article['sentiment']:.3f})")
            print(f"**Shared by:** @{article['shared_by']}")
            print(f"**URL:** {article['url']}")
            print(f"**Context:** \"{article['tweet_preview']}...\"")
            print(f"**Preview:** {article['preview']}...\n")
    
    # Influencer Activity
    if results['influencers']:
        print(f"## 👥 Top Influencers ({len(results['influencers'])} accounts >10k followers)\n")
        for inf in results['influencers'][:5]:
            sentiment_emoji = "🟢" if inf['sentiment'] > 0.05 else "🔴" if inf['sentiment'] < -0.05 else "🟡"
            print(f"### {sentiment_emoji} @{inf['username']} ({inf['followers']:,} followers)")
            print(f"> {inf['text'][:200]}{'...' if len(inf['text']) > 200 else ''}\n")
    
    # Reply Sentiment Highlight
    if results['reply_sentiments']:
        reply_compounds = [r['compound'] for r in results['reply_sentiments']]
        reply_avg = sum(reply_compounds) / len(reply_compounds)
        reply_emoji = "🟢" if reply_avg > 0.05 else "🔴" if reply_avg < -0.05 else "🟡"
        
        print(f"## 💬 Reply Sentiment\n")
        print(f"{reply_emoji} **Average reply sentiment:** {reply_avg:.3f}")
        print(f"Replies tend to be {'more bullish' if reply_avg > avg_sentiment else 'more bearish' if reply_avg < avg_sentiment else 'aligned'} compared to main tweets.\n")
    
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
        all_sentiments = results['sentiments'] + results['reply_sentiments']
        bearish = sorted(all_sentiments, key=lambda x: x['compound'])[:3]
        for item in bearish:
            item_type = item.get('type', 'tweet')
            print(f"- [{item_type.upper()}] @{item['username']}: {item['text'][:150]}...\n")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Analyze Twitter sentiment for stocks')
    parser.add_argument('tweets_file', help='Path to tweets JSON file')
    parser.add_argument('ticker', help='Stock ticker symbol')
    parser.add_argument('--replies', help='Path to replies JSON file')
    parser.add_argument('--follow-links', action='store_true', help='Fetch and analyze linked articles')
    
    args = parser.parse_args()
    
    analyze_tweets(args.tweets_file, args.ticker, args.replies, args.follow_links)
