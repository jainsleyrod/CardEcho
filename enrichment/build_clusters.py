# build_clusters.py
# -----------------------------------------------------------
# Build per-label clusters (question/complaint), name them,
# and store active centroids in the `clusters` table.
#
# Deps (install once):
#   uv pip install scikit-learn sentence-transformers numpy psycopg2-binary python-dotenv
# -----------------------------------------------------------

import os
import re
import numpy as np
from dotenv import load_dotenv
import psycopg2
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer

# ---------------------- config ----------------------
DAYS_LOOKBACK = 180
K_FOR = {"question": 8, "complaint": 10}   # tweak per label
RANDOM_STATE = 42
N_INIT = 10
MAX_TOP_TERMS = 10      # candidate phrases per cluster
JOIN_TOP = 3            # how many phrases to join in final name
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # 384-dim

# very generic or brand terms to suppress from labels
CUSTOM_STOP = {
    "know","need","help","question","issue","problem","thanks","hi","hello",
    "money","fee","fees","account","app","support","bank","card",
    "paypal","venmo","cashapp","cash","cash app","pay pal","ven mo"
}

_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]+")

# ---------------------- db helpers ----------------------
def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])

def parse_pgvector(txt: str) -> np.ndarray:
    # Many drivers return VECTOR as text like "[0.1,0.2,...]".
    if isinstance(txt, (list, tuple, np.ndarray)):
        return np.array(txt, dtype=np.float32)
    s = txt.strip().strip("[]")
    return np.fromstring(s, sep=",", dtype=np.float32) if s else np.zeros(384, dtype=np.float32)

def fetch_labeled_posts(cur, main_label: str):
    cur.execute(
        """
        SELECT p.id,
               COALESCE(p.title,'') || E'\n' || COALESCE(p.selftext,'') AS text,
               e.embedding::text
        FROM reddit_posts p
        JOIN post_enriched e ON e.post_id = p.id
        WHERE e.main_label = %s
          AND e.embedding IS NOT NULL
          AND p.created_utc >= NOW() - INTERVAL %s
        """,
        (main_label, f"{DAYS_LOOKBACK} days"),
    )
    rows = cur.fetchall()
    ids = [r[0] for r in rows]
    texts = [r[1] for r in rows]
    embs = np.vstack([parse_pgvector(r[2]) for r in rows]) if rows else np.zeros((0,384), dtype=np.float32)
    # normalize embeddings (cosine)
    embs = embs / (np.linalg.norm(embs, axis=1, keepdims=True) + 1e-12)
    return ids, texts, embs

def deactivate_old_clusters(cur, main_label: str):
    cur.execute("UPDATE clusters SET active = FALSE WHERE main_label = %s AND active = TRUE;", (main_label,))

def insert_clusters(cur, main_label: str, names, centroids, keywords):
    for idx, name in enumerate(names):
        centroid_literal = "[" + ",".join(f"{x:.6f}" for x in centroids[idx].tolist()) + "]"
        cur.execute(
            """
            INSERT INTO clusters (main_label, name, keywords, centroid, active)
            VALUES (%s, %s, %s, %s, TRUE)
            RETURNING cluster_id
            """,
            (main_label, name, keywords[idx] if keywords[idx] else None, centroid_literal),
        )

# ---------------------- keyword extraction ----------------------
def top_terms_per_cluster(texts, labels, max_terms=MAX_TOP_TERMS):
    """
    TF-IDF with English stopwords + bigrams + frequency filters.
    Returns a list (len=K) of candidate phrases for each cluster.
    """
    if not texts:
        return []

    vec = TfidfVectorizer(
        lowercase=True,
        token_pattern=_WORD_RE.pattern,
        ngram_range=(1, 2),        # unigrams + bigrams
        stop_words="english",
        max_df=0.6,                # drop very common features
        min_df=3,                  # require a little support
        max_features=8000,
        strip_accents="unicode",
    )
    X = vec.fit_transform(texts)
    vocab = np.array(vec.get_feature_names_out())
    K = labels.max() + 1 if len(labels) else 0

    terms_by_cluster = []
    for k in range(K):
        idx = np.where(labels == k)[0]
        if len(idx) == 0:
            terms_by_cluster.append([])
            continue
        tfidf_mean = np.asarray(X[idx].mean(axis=0)).ravel()
        order = tfidf_mean.argsort()[::-1]

        cleaned = []
        for i in order:
            term = vocab[i]
            tl = term.lower()
            # remove custom stopwords and very short terms
            if any(w in CUSTOM_STOP for w in tl.split()):
                continue
            if len(tl) < 3:
                continue
            cleaned.append(term)
            if len(cleaned) >= max_terms:
                break

        terms_by_cluster.append(cleaned)
    return terms_by_cluster

# ---------------------- naming by centroid similarity ----------------------
def choose_name_by_centroid_similarity(centroid: np.ndarray, candidates, embedder: SentenceTransformer, top_join=JOIN_TOP):
    """
    Embed each candidate phrase and pick the one closest to the cluster centroid.
    Builds a short label by joining top N candidates.
    """
    if not candidates:
        return None
    c = centroid / (np.linalg.norm(centroid) + 1e-12)
    cand_vecs = embedder.encode(candidates, normalize_embeddings=True)
    sims = np.dot(cand_vecs, c)
    ranked = [candidates[i] for i in np.argsort(-sims)]
    label = " / ".join([t.title() for t in ranked[:top_join]])
    return label

# ---------------------- main ----------------------
def main():
    embedder = SentenceTransformer(EMBED_MODEL)
    total = 0

    with get_db() as conn, conn.cursor() as cur:
        for main_label, K in K_FOR.items():
            ids, texts, embs = fetch_labeled_posts(cur, main_label)
            n = embs.shape[0]
            if n < max(10, K):
                print(f"Skipping {main_label}: only {n} items.")
                continue

            print(f"Clustering {n} {main_label} posts into K={K}...")
            km = KMeans(n_clusters=K, n_init=N_INIT, random_state=RANDOM_STATE)
            labels = km.fit_predict(embs)
            centroids = km.cluster_centers_
            centroids = centroids / (np.linalg.norm(centroids, axis=1, keepdims=True) + 1e-12)

            # get candidate phrases & pick names via centroid similarity
            terms = top_terms_per_cluster(texts, labels)
            names = []
            for k in range(K):
                cand = terms[k] if k < len(terms) else []
                name = choose_name_by_centroid_similarity(centroids[k], cand, embedder, top_join=JOIN_TOP)
                if not name:
                    name = f"{main_label.capitalize()} Cluster {k+1}"
                names.append(name)

            # replace active clusters with new set
            deactivate_old_clusters(cur, main_label)
            insert_clusters(cur, main_label, names, centroids, terms)
            total += K
            print(f"→ Created {K} active clusters for '{main_label}'.")
        conn.commit()

    print(f"✅ Built {total} clusters in total.")

if __name__ == "__main__":
    main()
