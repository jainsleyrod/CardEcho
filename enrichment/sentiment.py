import os
from dotenv import load_dotenv
import psycopg2
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TextClassificationPipeline

MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment"
BATCH_SIZE = 64
FETCH_LIMIT = 1000  # how many new posts to score per run

def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])

def fetch_posts_needing_sentiment(cur, limit=FETCH_LIMIT):
    # Posts missing from post_enriched OR with NULL sentiment_score
    cur.execute("""
        SELECT p.id,
               COALESCE(p.title,'') || E'\n' || COALESCE(p.selftext,'') AS text
        FROM reddit_posts p
        LEFT JOIN post_enriched e ON e.post_id = p.id
        WHERE e.post_id IS NULL
              OR e.sentiment_score IS NULL
        ORDER BY p.created_utc ASC
        LIMIT %s;
    """, (limit,))
    return cur.fetchall()  # [(id, text), ...]

def load_pipeline():
    tok = AutoTokenizer.from_pretrained(MODEL_NAME)
    mdl = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    return TextClassificationPipeline(
        model=mdl, tokenizer=tok,
        truncation=True, max_length=512,
        return_all_scores=True
    )

def probs_to_score(all_scores):
    """
    Convert model probs to an expected value on [-1, 1]
    all_scores looks like:
      [{'label':'negative','score':...}, {'label':'neutral','score':...}, {'label':'positive','score':...}]
    """
    label_map = {s['label'].lower(): s['score'] for s in all_scores}
    neg = label_map.get('negative', label_map.get('label_0', 0.0))
    neu = label_map.get('neutral',  label_map.get('label_1', 0.0))
    pos = label_map.get('positive', label_map.get('label_2', 0.0))
    return float(pos*1.0 + neu*0.0 + neg*(-1.0))

def upsert_sentiments(cur, rows):
    # rows = [(post_id, sentiment_score)]
    cur.executemany("""
        INSERT INTO post_enriched (post_id, sentiment_score)
        VALUES (%s, %s)
        ON CONFLICT (post_id)
        DO UPDATE SET sentiment_score = EXCLUDED.sentiment_score;
    """, rows)

def main():
    pipe = load_pipeline()
    total = 0
    with get_db() as conn, conn.cursor() as cur:
        posts = fetch_posts_needing_sentiment(cur)
        if not posts:
            print("No posts need sentiment.")
            return

        for i in range(0, len(posts), BATCH_SIZE):
            batch = posts[i:i+BATCH_SIZE]
            texts = [t for (_id, t) in batch]
            outputs = pipe(texts)
            to_upsert = []
            for (pid, _), scores in zip(batch, outputs):
                s = probs_to_score(scores)
                # clamp to [-1, 1]
                s = max(-1.0, min(1.0, s))
                to_upsert.append((pid, s))
            upsert_sentiments(cur, to_upsert)
            total += len(to_upsert)
        conn.commit()
    print(f"Sentiment scored for {total} post(s).")

if __name__ == "__main__":
    main()
