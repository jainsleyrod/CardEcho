# assign_subcategory.py
import os
import numpy as np
from dotenv import load_dotenv
import psycopg2

SIM_THRESHOLD = 0.25  # if best similarity is below this, label as "Other"
BATCH_SIZE = 1000

def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])

def parse_pgvector(txt):
    if isinstance(txt, (list, tuple, np.ndarray)):
        return np.array(txt, dtype=np.float32)
    s = txt.strip().strip("[]")
    return np.fromstring(s, sep=",", dtype=np.float32) if s else np.zeros(384, dtype=np.float32)

def fetch_active_clusters(cur):
    cur.execute("""
        SELECT cluster_id, main_label, name, centroid::text
        FROM clusters
        WHERE active = TRUE
    """)
    rows = cur.fetchall()
    clusters_by_label = {"question": [], "complaint": []}
    for cid, label, name, cent in rows:
        v = parse_pgvector(cent)
        v = v / (np.linalg.norm(v) + 1e-12)  # normalize
        clusters_by_label[label].append((cid, name, v))
    return clusters_by_label

def fetch_posts_to_assign(cur, limit=None):
    # posts that have label+embedding but missing cluster/subtype
    sql = """
        SELECT e.post_id, e.main_label, e.embedding::text
        FROM post_enriched e
        WHERE e.main_label IS NOT NULL
          AND e.embedding IS NOT NULL
          AND (e.cluster_id IS NULL OR e.subtype_name IS NULL)
    """
    if limit:
        sql += " LIMIT %s"
        cur.execute(sql, (limit,))
    else:
        cur.execute(sql)
    return cur.fetchall()

def assign_batch(rows, clusters_by_label):
    updates = []  # (cluster_id, subtype_name, post_id)
    for post_id, label, emb_txt in rows:
        C = clusters_by_label.get(label, [])
        if not C:
            continue  # no clusters for this label yet
        v = parse_pgvector(emb_txt)
        v = v / (np.linalg.norm(v) + 1e-12)
        centroids = np.vstack([c[2] for c in C])  # [K,384]
        sims = centroids @ v                      # cosine sim
        j = int(np.argmax(sims))
        best_sim = float(sims[j])
        best_id, best_name, _ = C[j]
        if SIM_THRESHOLD and best_sim < SIM_THRESHOLD:
            updates.append((None, "Other", post_id))
        else:
            updates.append((best_id, best_name, post_id))
    return updates

def upsert_assignments(cur, updates):
    cur.executemany("""
        UPDATE post_enriched
        SET cluster_id = %s,
            subtype_name = %s
        WHERE post_id = %s
    """, updates)

def main(limit=None):
    total = 0
    with get_db() as conn, conn.cursor() as cur:
        clusters_by_label = fetch_active_clusters(cur)
        rows = fetch_posts_to_assign(cur, limit=limit)
        if not rows:
            print("No posts need subcategory assignment.")
            return

        print(f"Assigning {len(rows)} posts...")
        for i in range(0, len(rows), BATCH_SIZE):
            batch = rows[i:i+BATCH_SIZE]
            updates = assign_batch(batch, clusters_by_label)
            if updates:
                upsert_assignments(cur, updates)
                total += len(updates)
                print(f"Assigned {total}/{len(rows)} posts so far...")

        conn.commit()
    print(f"Assigned subcategories to {total} post(s).")

if __name__ == "__main__":
    main()

