from datetime import datetime, timedelta, timezone

from .db import get_connection


def get_window_bounds():
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=180)
    end = now - timedelta(days=2)
    return start, end


def delete_out_of_window() -> int:
    start, end = get_window_bounds()
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM reddit_posts
                WHERE created_utc < %s OR created_utc > %s
                """,
                (start, end),
            )
            return cur.rowcount or 0
    finally:
        conn.close()


# need to add more logic later to delete sentiment data linked to deleted posts
