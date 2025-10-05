from __future__ import annotations

import json
from typing import Dict, Any, Iterable, Optional, Tuple

from .db import get_connection


INSERT_SQL = """
INSERT INTO reddit_posts (
    id, title, selftext, author, author_fullname, subreddit, subreddit_id,
    permalink, url, is_self, is_video, over_18, created_utc, score,
    num_comments, upvote_ratio, raw
) VALUES (
    %(id)s, %(title)s, %(selftext)s, %(author)s, %(author_fullname)s, %(subreddit)s, %(subreddit_id)s,
    %(permalink)s, %(url)s, %(is_self)s, %(is_video)s, %(over_18)s, %(created_utc)s, %(score)s,
    %(num_comments)s, %(upvote_ratio)s, %(raw)s
)
ON CONFLICT (id) DO NOTHING
"""


def upsert_posts(records: Iterable[Dict[str, Any]]) -> Tuple[int, Optional[Dict[str, Any]]]:
    """
    Insert with ON CONFLICT DO NOTHING.
    Returns (num_inserted, newest_record_inserted) where newest is by created_utc.
    """
    conn = get_connection()
    newest: Optional[Dict[str, Any]] = None
    inserted = 0
    try:
        with conn:
            with conn.cursor() as cur:
                for rec in records:
                    cur.execute(INSERT_SQL, {
                        **rec,
                        "raw": json.dumps(rec.get("raw")) if rec.get("raw") is not None else None,
                    })
                    # rowcount is unreliable for INSERT ... DO NOTHING; do a quick select to confirm
                    cur.execute("SELECT 1 FROM reddit_posts WHERE id = %s", (rec["id"],))
                    exists = cur.fetchone() is not None
                    if exists:
                        inserted += 1
                        if newest is None or rec["created_utc"] > newest["created_utc"]:
                            newest = rec
        return inserted, newest
    finally:
        conn.close()



