"""
Reddit Community Research Tool
Read-only analysis of public subreddit discussions.
Respects all Reddit API rate limits.
"""
import argparse
import json
import os
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import praw
from dotenv import load_dotenv

load_dotenv()

# ── Rate limit config ─────────────────────────────────────────────────────────
MAX_REQUESTS_PER_MINUTE = 30   # Reddit allows 60; we use half
REQUEST_DELAY_SECONDS   = 2.0  # 30 req/min = 2s between requests


def build_reddit_client() -> praw.Reddit:
    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=os.environ.get(
            "REDDIT_USER_AGENT",
            "CommunityResearch:v1.0 (personal research tool)",
        ),
        ratelimit_seconds=300,  # wait up to 5 min if rate limited
    )


def analyze_subreddit(
    subreddit_name: str,
    keywords: list[str],
    post_limit: int = 100,
) -> dict:
    """
    Read public posts from a subreddit and analyze discussion patterns.
    Returns structured trend report.
    """
    reddit = build_reddit_client()
    subreddit = reddit.subreddit(subreddit_name)

    keyword_counts: Counter = Counter()
    top_posts: list[dict] = []
    engagement_by_keyword: dict[str, list[int]] = {kw: [] for kw in keywords}
    total_posts_read = 0
    request_count = 0

    print(f"Analyzing r/{subreddit_name} — reading up to {post_limit} posts...")

    for submission in subreddit.hot(limit=post_limit):
        time.sleep(REQUEST_DELAY_SECONDS)
        request_count += 1
        total_posts_read += 1

        text = f"{submission.title} {submission.selftext}".lower()

        # Count keyword occurrences
        matched_keywords = []
        for kw in keywords:
            if kw.lower() in text:
                keyword_counts[kw] += 1
                engagement_by_keyword[kw].append(submission.score)
                matched_keywords.append(kw)

        # Track high-engagement posts
        if submission.score > 100 and matched_keywords:
            top_posts.append({
                "title":    submission.title,
                "score":    submission.score,
                "url":      f"https://reddit.com{submission.permalink}",
                "keywords": matched_keywords,
                "created":  datetime.fromtimestamp(submission.created_utc).isoformat(),
            })

        # Status update every 25 posts
        if total_posts_read % 25 == 0:
            print(f"  Read {total_posts_read} posts, {request_count} API calls so far")

    # Compute average engagement per keyword
    keyword_engagement = {}
    for kw, scores in engagement_by_keyword.items():
        keyword_engagement[kw] = {
            "mention_count": keyword_counts.get(kw, 0),
            "avg_score":     round(sum(scores) / len(scores), 1) if scores else 0,
            "max_score":     max(scores) if scores else 0,
        }

    # Sort keywords by mention count
    ranked_keywords = sorted(
        keyword_engagement.items(),
        key=lambda x: x[1]["mention_count"],
        reverse=True,
    )

    return {
        "subreddit":        subreddit_name,
        "analyzed_at":      datetime.utcnow().isoformat(),
        "posts_analyzed":   total_posts_read,
        "api_calls_made":   request_count,
        "keyword_trends":   dict(ranked_keywords),
        "top_posts":        sorted(top_posts, key=lambda x: x["score"], reverse=True)[:10],
        "summary": {
            "most_discussed": ranked_keywords[0][0] if ranked_keywords else None,
            "total_keyword_mentions": sum(keyword_counts.values()),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Analyze Reddit community discussion trends")
    parser.add_argument("--subreddit", required=True, help="Subreddit name (without r/)")
    parser.add_argument("--keywords",  required=True, help="Comma-separated keywords to track")
    parser.add_argument("--limit",     type=int, default=100, help="Max posts to read (default: 100)")
    args = parser.parse_args()

    keywords = [kw.strip() for kw in args.keywords.split(",")]

    report = analyze_subreddit(
        subreddit_name=args.subreddit,
        keywords=keywords,
        post_limit=args.limit,
    )

    # Save report
    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"{args.subreddit.lower()}_trends.json"
    with open(output_file, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nDone. {report['posts_analyzed']} posts analyzed, {report['api_calls_made']} API calls.")
    print(f"Report saved to: {output_file}")
    print(f"\nTop keywords by mention:")
    for kw, data in report["keyword_trends"].items():
        print(f"  {kw}: {data['mention_count']} mentions, avg score {data['avg_score']}")


if __name__ == "__main__":
    main()
