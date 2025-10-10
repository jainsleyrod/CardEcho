import os
from dotenv import load_dotenv
import psycopg2


DDL_ENABLE_VECTOR = "CREATE EXTENSION IF NOT EXISTS vector;"


DDL_POST_ENRICHED = """
CREATE TABLE IF NOT EXISTS post_enriched (
    post_id         TEXT PRIMARY KEY,  -- FK to reddit_posts.id
    sentiment_score REAL,              -- -1..+1
    main_label      TEXT CHECK (main_label IN ('question','complaint','praise')),
    subtype_name    TEXT,              -- e.g. 'Account Access', 'Money Holds'
    cluster_id      INTEGER,           -- linked cluster id
    embedding       VECTOR(384),       -- post embedding
    FOREIGN KEY (post_id) REFERENCES reddit_posts(id) ON DELETE CASCADE
);
"""

DDL_CLUSTERS = """
CREATE TABLE IF NOT EXISTS clusters (
    cluster_id   SERIAL PRIMARY KEY,
    main_label   TEXT CHECK (main_label IN ('question','complaint')),
    name         TEXT,                 -- cluster name e.g. 'Verification'
    keywords     TEXT[],               -- optional list of top words
    centroid     VECTOR(384),          -- average embedding for this cluster
    active       BOOLEAN DEFAULT TRUE,
    created_at   TIMESTAMPTZ DEFAULT NOW()
);
"""

DDL_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_post_enriched_label ON post_enriched(main_label);",
    "CREATE INDEX IF NOT EXISTS idx_post_enriched_cluster ON post_enriched(cluster_id);",
    "CREATE INDEX IF NOT EXISTS idx_post_enriched_embedding ON post_enriched USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);",
    "CREATE INDEX IF NOT EXISTS idx_clusters_label_active ON clusters(main_label, active);"
]

def create_analysis_tables():
    load_dotenv()
    conn = psycopg2.connect(os.environ["SUPABASE_DB_URL"])
    conn.autocommit = True
    with conn, conn.cursor() as cur:
        # Enable pgvector + create tables + indexes
        cur.execute(DDL_ENABLE_VECTOR)
        cur.execute(DDL_POST_ENRICHED)
        cur.execute(DDL_CLUSTERS)
        for ddl in DDL_INDEXES:
            cur.execute(ddl)
    conn.close()
    print("Tables created successfully with pgvector support.")

if __name__ == "__main__":
    create_analysis_tables()
