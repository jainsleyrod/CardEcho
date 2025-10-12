from __future__ import annotations

from datetime import datetime
from typing import Optional, Iterable

from prefect import flow, task

from etl.housekeeping import delete_out_of_window
from etl.watermark import read_watermark, upsert_watermark
from etl.extract import init_reddit, iter_new_posts_since, iter_new_posts_for_subreddit, SUBREDDITS
from etl.transform import to_record
from etl.load import upsert_posts

# Enrichment imports
from enrichment.sentiment import main as sentiment_main
from enrichment.classify_step import main as classify_main
from enrichment.assign_subcategory import main as subcategory_main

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


# Enrichment tasks
@task
def sentiment_analysis_task() -> None:
    """Run sentiment analysis on new posts."""
    sentiment_main()


@task
def classification_task() -> None:
    """Classify posts as questions or complaints and generate embeddings."""
    classify_main()


@task
def subcategory_assignment_task() -> None:
    """Assign subcategories to classified posts."""
    subcategory_main()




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


@flow(name="reddit_enrichment")
def reddit_enrichment() -> None:
    """Run enrichment pipeline on all posts."""
    # Run enrichment steps in sequence
    sentiment_analysis_task()
    classification_task()
    subcategory_assignment_task()


@flow(name="reddit_daily_pipeline")
def reddit_daily_pipeline() -> None:
    """Complete daily pipeline: ETL + Enrichment."""
    # First run ETL to get new posts
    reddit_daily_etl()
    
    # Then run enrichment on all posts (including new ones)
    reddit_enrichment()


def run_daily():
    # Users can schedule in Prefect UI or call this function daily via OS scheduler
    reddit_daily_pipeline()


def run_etl_only():
    """Run only the ETL flow (for testing or manual runs)."""
    reddit_daily_etl()


def run_enrichment_only():
    """Run only the enrichment flow (for testing or manual runs)."""
    reddit_enrichment()


# Deployment configuration
if __name__ == "__main__":
    # For local testing
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "etl":
            run_etl_only()
        elif sys.argv[1] == "enrichment":
            run_enrichment_only()
        elif sys.argv[1] == "full":
            run_daily()
        else:
            print("Usage: python prefect_flow.py [etl|enrichment|full]")
    else:
        # Default to full pipeline
        run_daily()
