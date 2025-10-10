import os
import numpy as np
from dotenv import load_dotenv
import psycopg2
from sentence_transformers import SentenceTransformer

BATCH_SIZE = 256
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # 384-dim embeddings

# --------------------------------------------------------------------------- #
#  Database helpers
# --------------------------------------------------------------------------- #
def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])

def fetch_posts_needing_classification(cur, limit=None):
    """
    Fetch posts that already have sentiment but are missing main_label or embedding.
    """
    sql = """
        SELECT p.id,
               COALESCE(p.title,'') || E'\n' || COALESCE(p.selftext,'') AS text
        FROM reddit_posts p
        JOIN post_enriched e ON e.post_id = p.id
        WHERE (e.main_label IS NULL OR e.embedding IS NULL)
        ORDER BY p.created_utc ASC
    """
    if limit:
        sql += " LIMIT %s"
        cur.execute(sql, (limit,))
    else:
        cur.execute(sql)
    return cur.fetchall()  # [(id, text), ...]

def upsert_labels_and_embeddings(cur, rows):
    """
    rows = [(post_id, main_label, embedding_vector_literal)]
    """
    cur.executemany("""
        INSERT INTO post_enriched (post_id, main_label, embedding)
        VALUES (%s, %s, %s)
        ON CONFLICT (post_id)
        DO UPDATE SET
            main_label = EXCLUDED.main_label,
            embedding  = EXCLUDED.embedding;
    """, rows)

# --------------------------------------------------------------------------- #
#  Embedding + classification
# --------------------------------------------------------------------------- #
def to_pgvector(vec: np.ndarray) -> str:
    """Convert numpy array to pgvector literal like "[0.1,0.2,...]"."""
    return "[" + ",".join(f"{x:.6f}" for x in vec.tolist()) + "]"

def classify_batch(model: SentenceTransformer, texts):
    """
    Classify each post as 'question' or 'complaint' using semantic similarity only.
    """
    # Encode post texts → shape [N, 384]
    E = model.encode(texts, batch_size=BATCH_SIZE, show_progress_bar=False, normalize_embeddings=True)
    E = np.array(E, dtype=np.float32)

    # Two semantic prototypes
    prototypes = [
        "A user asking for help or guidance.",             # question
        "A user expressing dissatisfaction or a problem."  # complaint
    ]
    P = model.encode(prototypes, normalize_embeddings=True)
    P = np.array(P, dtype=np.float32)
    sims = E @ P.T  # cosine similarity (dot product since normalized)

    idx_to_label = {0: "question", 1: "complaint"}

    out = []
    for i in range(E.shape[0]):
        j = int(np.argmax(sims[i]))   # pick nearest prototype
        label = idx_to_label[j]
        out.append((label, to_pgvector(E[i])))
    return out

# --------------------------------------------------------------------------- #
#  Main pipeline
# --------------------------------------------------------------------------- #
def main(limit=None):
    print("🔹 Loading embedding model...")
    model = SentenceTransformer(EMBED_MODEL)
    print("Model loaded.")

    total = 0
    with get_db() as conn, conn.cursor() as cur:
        posts = fetch_posts_needing_classification(cur, limit=limit)
        if not posts:
            print("No posts need classification or embedding.")
            return

        print(f"Processing {len(posts)} posts...")
        for i in range(0, len(posts), BATCH_SIZE):
            batch = posts[i:i+BATCH_SIZE]
            texts = [t for (_id, t) in batch]

            results = classify_batch(model, texts)
            upserts = []
            for (pid, _text), (label, vec_lit) in zip(batch, results):
                upserts.append((pid, label, vec_lit))

            upsert_labels_and_embeddings(cur, upserts)
            total += len(upserts)
            print(f"Processed {total}/{len(posts)} posts so far...")

        conn.commit()
    print(f"✅ Classified and embedded {total} post(s).")

if __name__ == "__main__":
    main()
