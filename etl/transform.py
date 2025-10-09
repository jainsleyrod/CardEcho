from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Tuple


def clean_text(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    return text


def normalize_author(author_obj) -> Tuple[Optional[str], Optional[str]]:
    try:
        name = getattr(author_obj, "name", None)
    except Exception:
        name = None
    fullname = None
    return name, fullname


def to_record(submission) -> Dict[str, Any]:
    created_dt = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)
    record: Dict[str, Any] = {
        "id": submission.id,
        "title": clean_text(getattr(submission, "title", None)),
        "selftext": clean_text(getattr(submission, "selftext", None)),
        "subreddit": getattr(submission, "subreddit", None).display_name if getattr(submission, "subreddit", None) else None,
        "permalink": f"https://www.reddit.com{getattr(submission, 'permalink', '')}",
        "url": getattr(submission, "url", None),
        "created_utc": created_dt,
        "score": getattr(submission, "score", None),
        "num_comments": getattr(submission, "num_comments", None),
        # Store a safe, JSON-serializable subset as raw payload for audit
        "raw": {
            "id": getattr(submission, "id", None),
            "name": getattr(submission, "name", None),
            "subreddit": getattr(submission, "subreddit", None).display_name if getattr(submission, "subreddit", None) else None,
            "permalink": f"https://www.reddit.com{getattr(submission, 'permalink', '')}",
            "created_utc": getattr(submission, "created_utc", None),
            "num_comments": getattr(submission, "num_comments", None),
            "score": getattr(submission, "score", None),
            "url": getattr(submission, "url", None),
            "title": getattr(submission, "title", None),
            "selftext": getattr(submission, "selftext", None),
        },
    }
    return record



