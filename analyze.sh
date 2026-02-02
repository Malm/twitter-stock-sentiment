#!/bin/bash

# Twitter Stock Sentiment Analyzer
# Usage: ./analyze.sh TICKER [--days N] [--no-replies] [--no-links]

set -e

TICKER="${1}"
DAYS=7
NUM_TWEETS=100
FETCH_REPLIES=1
FOLLOW_LINKS=1

if [ -z "$TICKER" ]; then
    echo "Usage: $0 TICKER [--days N] [--no-replies] [--no-links]"
    echo "Example: $0 AAPL --days 30"
    exit 1
fi

# Parse optional arguments
shift
while [[ $# -gt 0 ]]; do
    case $1 in
        --days)
            DAYS="$2"
            shift 2
            ;;
        --no-replies)
            FETCH_REPLIES=0
            shift
            ;;
        --no-links)
            FOLLOW_LINKS=0
            shift
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Add $ prefix for cashtag search
CASHTAG="\$$TICKER"

echo "🐦 Fetching tweets for $CASHTAG..."

# Create temp directory for data
TEMP_DIR=$(mktemp -d)
TWEETS_FILE="$TEMP_DIR/tweets.json"
REPLIES_FILE="$TEMP_DIR/replies.json"

# Fetch tweets using bird CLI
if ! command -v bird &> /dev/null; then
    echo "❌ bird CLI not found. Install with: brew install steipete/tap/bird"
    exit 1
fi

# Search for cashtag (bird CLI handles the search)
bird search "$CASHTAG" -n "$NUM_TWEETS" --json > "$TWEETS_FILE" 2>/dev/null || {
    echo "❌ Failed to fetch tweets. Check your bird authentication."
    exit 1
}

# Check if we got any tweets
TWEET_COUNT=$(cat "$TWEETS_FILE" | jq length)
if [ "$TWEET_COUNT" -eq 0 ]; then
    echo "⚠️  No tweets found for $CASHTAG"
    exit 0
fi

echo "📊 Found $TWEET_COUNT tweets"

# Fetch replies for top tweets (if enabled)
if [ "$FETCH_REPLIES" -eq 1 ]; then
    echo "💬 Fetching replies to top tweets..."
    
    # Extract tweet IDs from top 10 tweets (by engagement)
    TWEET_IDS=$(cat "$TWEETS_FILE" | jq -r '[.[] | {id: .id, engagement: ((.public_metrics.like_count // 0) + (.public_metrics.retweet_count // 0) + (.public_metrics.reply_count // 0))}] | sort_by(.engagement) | reverse | .[0:10] | .[].id')
    
    echo "[]" > "$REPLIES_FILE"
    
    REPLY_COUNT=0
    for TWEET_ID in $TWEET_IDS; do
        echo "  Fetching replies for tweet $TWEET_ID..."
        REPLIES=$(bird replies "$TWEET_ID" -n 20 --json 2>/dev/null || echo "[]")
        
        # Merge replies into main file
        if [ "$REPLIES" != "[]" ]; then
            CURRENT_REPLIES=$(cat "$REPLIES_FILE")
            echo "$CURRENT_REPLIES" "$REPLIES" | jq -s 'add' > "$REPLIES_FILE"
            REPLY_COUNT=$((REPLY_COUNT + $(echo "$REPLIES" | jq length)))
        fi
        
        # Rate limiting - wait 2 seconds between requests
        sleep 2
    done
    
    echo "  ✅ Fetched $REPLY_COUNT replies"
else
    echo "[]" > "$REPLIES_FILE"
fi

echo "🧠 Analyzing sentiment..."

# Run sentiment analysis with optional link following
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$FOLLOW_LINKS" -eq 1 ]; then
    python3 "$SCRIPT_DIR/sentiment.py" "$TWEETS_FILE" "$TICKER" --replies "$REPLIES_FILE" --follow-links
else
    python3 "$SCRIPT_DIR/sentiment.py" "$TWEETS_FILE" "$TICKER" --replies "$REPLIES_FILE"
fi

# Cleanup
rm -rf "$TEMP_DIR"

echo "✅ Analysis complete!"
