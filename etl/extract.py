from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Iterable, Optional, Any

import praw
from dotenv import load_dotenv


SUBREDDITS = ["paypal", "CashApp", "venmo", "zelle"]


def init_reddit() -> praw.Reddit:
    load_dotenv()
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT", "CardEcho ETL/0.1")
    if not client_id or not client_secret:
        raise RuntimeError("Missing Reddit API credentials in environment.")
    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
        read_only=True,
    )
    return reddit


def get_end_bound() -> datetime:
    now = datetime.now(timezone.utc)
    return now - timedelta(days=2)


def iter_new_posts_since(reddit: praw.Reddit, watermark_created: Optional[datetime]) -> Iterable[Any]:
    """
    Iterate newest -> older until we pass the later of (watermark_created) or (now-3 months).
    Always stop at now-2 days upper bound.
    Scrapes from multiple subreddits: paypal, CashApp, venmo, zelle
    """
    end_bound = get_end_bound()
    start_bound = datetime.now(timezone.utc) - timedelta(days=180)
    if watermark_created and watermark_created > start_bound:
        start_bound = watermark_created

    for subreddit_name in SUBREDDITS:
        subreddit = reddit.subreddit(subreddit_name)
        for submission in subreddit.new(limit=None):
            created_dt = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)
            if created_dt > end_bound:
                continue
            if created_dt < start_bound:
                break
            yield submission


def iter_new_posts_for_subreddit(reddit: praw.Reddit, subreddit_name: str, watermark_created: Optional[datetime]) -> Iterable[Any]:
    """
    Iterate posts for a specific subreddit with its own watermark.
    """
    end_bound = get_end_bound()
    start_bound = datetime.now(timezone.utc) - timedelta(days=180)
    if watermark_created and watermark_created > start_bound:
        start_bound = watermark_created

    subreddit = reddit.subreddit(subreddit_name)
    for submission in subreddit.new(limit=None):
        created_dt = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)
        if created_dt > end_bound:
            continue
        if created_dt < start_bound:
            break
        yield submission



