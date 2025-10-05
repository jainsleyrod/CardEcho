import os
from dotenv import load_dotenv
import psycopg2

DDL_POSTS_TABLE = """
CREATE TABLE IF NOT EXISTS reddit_posts (
    id               TEXT PRIMARY KEY,                -- Reddit base36 post id
    title            TEXT NOT NULL,
    selftext         TEXT,
    author           TEXT,
    author_fullname  TEXT,
    subreddit        TEXT NOT NULL,
    subreddit_id     TEXT,
    permalink        TEXT,
    url              TEXT,
    is_self          BOOLEAN,
    is_video         BOOLEAN,
    over_18          BOOLEAN,
    created_utc      TIMESTAMPTZ NOT NULL,
    score            INTEGER,
    num_comments     INTEGER,
    upvote_ratio     REAL,
    retrieved_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    raw              JSONB                             -- optional: store full payload for auditing/debug
);
"""

DDL_IDX_1 = """
CREATE INDEX IF NOT EXISTS idx_reddit_posts_subreddit_created
ON reddit_posts (subreddit, created_utc DESC);
"""

DDL_IDX_2 = """
CREATE INDEX IF NOT EXISTS idx_reddit_posts_score
ON reddit_posts (score);
"""

DDL_WATERMARK = """
CREATE TABLE IF NOT EXISTS etl_watermark (
    source            TEXT PRIMARY KEY,               -- e.g. 'r/CreditCards'
    last_created_utc  TIMESTAMPTZ NOT NULL,           -- watermark timestamp
    last_id           TEXT NOT NULL,                  -- tie-breaker when timestamps are equal
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

def create_tables():
    load_dotenv()  # optional if you keep SUPABASE_DB_URL in .env
    conn = psycopg2.connect(os.environ["SUPABASE_DB_URL"])
    conn.autocommit = True
    with conn, conn.cursor() as cur:
        # Create tables
        cur.execute(DDL_POSTS_TABLE)
        cur.execute(DDL_WATERMARK)
        # Indexes
        cur.execute(DDL_IDX_1)
        cur.execute(DDL_IDX_2)
    conn.close()
    print("Tables and indexes ensured.")

if __name__ == "__main__":
    create_tables()
