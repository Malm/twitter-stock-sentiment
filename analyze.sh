#!/bin/bash

# Twitter Stock Sentiment Analyzer
# Usage: ./analyze.sh TICKER [--days N]

set -e

TICKER="${1}"
DAYS=7
NUM_TWEETS=100

if [ -z "$TICKER" ]; then
    echo "Usage: $0 TICKER [--days N]"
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

echo "📊 Analyzing $TWEET_COUNT tweets..."

# Run sentiment analysis
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "$SCRIPT_DIR/sentiment.py" "$TWEETS_FILE" "$TICKER"

# Cleanup
rm -rf "$TEMP_DIR"

echo "✅ Analysis complete!"
