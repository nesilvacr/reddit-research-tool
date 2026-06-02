# Reddit Community Research Tool

A personal, read-only tool for analyzing public discussion trends in Reddit communities.

## Purpose

This tool reads public Reddit posts and comments to identify recurring topics, frequently asked questions, common pain points, and engagement patterns within specific communities.

**What it does:**
- Reads public subreddit posts via the official Reddit API
- Counts keyword frequency across discussions
- Identifies posts with unusually high engagement
- Generates local JSON reports with trend summaries
- Respects all Reddit API rate limits

**What it does NOT do:**
- Create posts, comments, or messages
- Vote on content
- Access private communities or user data
- Contact Reddit users
- Train AI/ML models
- Redistribute Reddit content

## Use Case

Personal research to understand what topics, questions, and challenges are most discussed in business and marketing communities. Results are used for personal learning and private content planning.

## Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install praw python-dotenv
```

## Configuration

Create a `.env` file (never committed to this repo):

```
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USER_AGENT=CommunityResearch:v1.0 (by /u/your_username)
```

## Usage

```bash
# Analyze a subreddit
python analyze.py --subreddit Entrepreneur --keywords "marketing,revenue,growth" --limit 100

# Output: reports/entrepreneur_trends.json
```

## Rate Limiting

The tool enforces a maximum of **30 requests per minute** (well below Reddit's 60/min limit) with automatic backoff on 429 responses. Typical session: 50–150 API calls total.

## Privacy & Compliance

- Only reads publicly visible content
- No personal user data collected or stored
- Raw API data retained locally for maximum 30 days
- No redistribution, resale, or dataset publication
- Complies with Reddit's API Terms of Service and Data Policy

## License

MIT — personal use only. Not for redistribution or commercial resale.
