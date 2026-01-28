# Reddit Research Tool

Personal market research and sentiment analysis tool for monitoring Reddit discussions.

## Purpose

Read-only tool for:
- Monitoring subreddit discussions for market research
- Searching for specific topics across Reddit
- Tracking sentiment and pain points in relevant communities

**This tool does NOT:**
- Post, comment, or interact with Reddit
- Scrape data for resale
- Train AI models
- Violate Reddit's Terms of Service

## Setup

1. Set environment variables:
```bash
export REDDIT_CLIENT_ID="your_client_id"
export REDDIT_CLIENT_SECRET="your_client_secret"
```

2. Install dependencies:
```bash
pip install requests
```

## Usage

Search within a subreddit:
```bash
python reddit_research.py search --subreddit personalfinance --query "annuity advice" --limit 10
```

Search all of Reddit:
```bash
python reddit_research.py search --query "retirement planning" --limit 10
```

Get hot posts from a subreddit:
```bash
python reddit_research.py hot --subreddit entrepreneur --limit 20
```

## Rate Limits

This tool respects Reddit's API rate limits:
- OAuth clients: 60 requests/minute
- Personal use only, low volume (<100 requests/day typical)

## License

MIT - Personal use only.
