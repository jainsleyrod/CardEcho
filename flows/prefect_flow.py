from __future__ import annotations

from datetime import datetime
from typing import Optional, Iterable

from prefect import flow, task

from etl.housekeeping import delete_out_of_window
from etl.watermark import read_watermark, upsert_watermark
from etl.extract import init_reddit, iter_new_posts_since, iter_new_posts_for_subreddit, SUBREDDITS
from etl.transform import to_record
from etl.load import upsert_posts

SCORE_THRESHOLD = 1
COMMENTS_THRESHOLD = 1


@task
def housekeeping_task() -> int:
    return delete_out_of_window()


@task
def read_watermark_task(source: str) -> Optional[tuple[datetime, str]]:
    return read_watermark(source)


@task
def extract_task(watermark_created: Optional[datetime]) -> Iterable:  # returns submissions iterator
    reddit = init_reddit()
    return list(iter_new_posts_since(reddit, watermark_created))


@task
def extract_subreddit_task(subreddit_name: str, watermark_created: Optional[datetime]) -> Iterable:
    """Extract posts for a specific subreddit."""
    reddit = init_reddit()
    return list(iter_new_posts_for_subreddit(reddit, subreddit_name, watermark_created))


@task
def transform_task(submissions: Iterable) -> list:
    return [to_record(s) for s in submissions]


@task
def filter_task(records: list, score_threshold: int = SCORE_THRESHOLD, comments_threshold: int = COMMENTS_THRESHOLD) -> list:
    return [
        r for r in records
        if ((r.get("score") or 0) > score_threshold) or ((r.get("num_comments") or 0) > comments_threshold)
    ]


@task
def load_task(records: list) -> tuple[int, Optional[dict]]:
    return upsert_posts(records)


@task
def write_watermark_task(source: str, newest_record: Optional[dict]) -> None:
    if newest_record is None:
        return
    upsert_watermark(source, newest_record["created_utc"], newest_record["id"])


@flow(name="reddit_daily_etl")
def reddit_daily_etl() -> None:
    """Process each subreddit individually with its own watermark."""
    housekeeping_task()
    
    # Process each subreddit sequentially (like the original working version)
    for subreddit_name in SUBREDDITS:
        source = f"r/{subreddit_name}"
        wm = read_watermark_task(source)
        wm_created = wm[0] if wm else None
        submissions = extract_subreddit_task(subreddit_name, wm_created)
        records = transform_task(submissions)
        filtered = filter_task(records)
        inserted, newest = load_task(filtered)
        write_watermark_task(source, newest)


def run_daily():
    # Users can schedule in Prefect UI or call this function daily via OS scheduler
    reddit_daily_etl()



