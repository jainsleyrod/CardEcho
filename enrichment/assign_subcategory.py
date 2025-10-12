# assign_subcategory.py
import os
import numpy as np
from dotenv import load_dotenv
import psycopg2
from sentence_transformers import SentenceTransformer
import re

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SIM_THRESHOLD = 0.20  # minimum similarity to assign to a category
BATCH_SIZE = 1000

# Predefined categories with representative phrases for semantic matching
PREDEFINED_CATEGORIES = {
    "question": {
        "How-To / Usage Questions": [
            "how to send money", "how to receive money", "how to verify identity",
            "how to change card", "how to change email", "how to use", "how to do",
            "step by step", "tutorial", "instructions", "guide", "help with"
        ],
        "Policy / Limit Clarifications": [
            "transfer limits", "spending limits", "daily limit", "weekly limit",
            "regional availability", "usage restrictions", "policy", "terms",
            "what are limits", "maximum amount", "limit exceeded"
        ],
        "Technical / App Questions": [
            "qr not working", "failed payment error", "bug troubleshooting",
            "feature not working", "app issue", "technical problem", "error message",
            "why not working", "troubleshoot", "fix problem", "app not working",
            "technical help", "error code", "system issue", "app problem",
            "software issue", "technical support", "bug fix", "app troubleshooting"
        ],
        "Dispute / Refund Queries": [
            "how to file dispute", "refund timeline", "when will refund",
            "dispute process", "chargeback", "refund status", "money back",
            "dispute resolution", "refund request"
        ],
        "Account Setup / Verification": [
            "id verification", "kyc verification", "upload id", "verify identity",
            "change account info", "re-register", "reset account", "account setup",
            "new account", "registration", "sign up"
        ],
        "Security / Fraud Concerns": [
            "suspicious charge", "report scam", "fake message", "phishing",
            "security concern", "fraud report", "suspicious activity",
            "account security", "is this legit", "scam alert"
        ],
        "Transfer / Balance Issues": [
            "money not received", "pending transfer", "missing balance",
            "where is money", "transfer status", "balance missing",
            "money stuck", "transfer delayed", "balance not updated"
        ],
        "General Advice / Comparison": [
            "paypal vs cashapp", "which is better", "recommendation",
            "best platform", "comparison", "should i use", "advice",
            "pros and cons", "which to choose"
        ]
    },
    "complaint": {
        "Account Access / Lockout": [
            "trouble logging in", "locked account", "frozen account",
            "verification loop", "can't log in", "account locked",
            "login issues", "access denied", "account suspended",
            "verification stuck", "locked out"
        ],
        "Payment Failure / Delay": [
            "payment stuck", "payment not going through", "failed transfer",
            "processing delay", "transfer failed", "payment error",
            "money not sent", "transaction failed", "payment pending",
            "stuck payment", "delayed transfer"
        ],
        "Unauthorized Transactions / Fraud": [
            "hacked account", "scam report", "unknown withdrawal",
            "identity theft", "unauthorized transaction", "fraudulent charge",
            "money stolen", "account compromised", "fraud alert",
            "suspicious activity", "unauthorized access"
        ],
        "Refund Issues": [
            "refund not received", "chargeback delay", "unresponsive support",
            "refund pending", "money not returned", "refund problem",
            "chargeback issue", "dispute not resolved", "refund stuck"
        ],
        "Customer Support Problems": [
            "poor customer service", "unhelpful support", "no response",
            "bad customer service", "support sucks", "can't reach support",
            "support unresponsive", "terrible support", "no help",
            "customer service", "support team", "help desk", "contact support",
            "support ticket", "customer care", "service rep", "support chat",
            "phone support", "email support", "live chat", "support line"
        ],
        "Card / Bank Link Errors": [
            "linking debit card", "linking credit card", "bank connection failed",
            "card not working", "bank link error", "card declined",
            "banking issues", "card verification failed", "link card problem"
        ],
        "Feature Bugs / App Errors": [
            "button not working", "app crashed", "qr not loading",
            "link not loading", "feature bug", "app error",
            "technical bug", "feature broken", "app not working",
            "bug in app", "feature not working", "app issues", "technical issues",
            "app problems", "software bug", "application error", "system error",
            "glitch", "malfunction", "not responding", "frozen app", "app freeze"
        ],
        "Fees / Deductions": [
            "unexpected charges", "hidden fees", "high transaction costs",
            "unclear fees", "fee too high", "unexpected deduction",
            "fee dispute", "wrong fee", "excessive charges",
            "fee problem", "charged too much"
        ],
        "Account Closure / Ban": [
            "account suddenly closed", "unable to reopen", "unclear suspension",
            "account banned", "account terminated", "permanent ban",
            "account closed without reason", "suspended account",
            "banned for no reason", "account closure"
        ]
    }
}

def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])

def parse_pgvector(txt):
    if isinstance(txt, (list, tuple, np.ndarray)):
        return np.array(txt, dtype=np.float32)
    s = txt.strip().strip("[]")
    return np.fromstring(s, sep=",", dtype=np.float32) if s else np.zeros(384, dtype=np.float32)

def create_category_embeddings(model):
    """Create embeddings for all category representative phrases"""
    category_embeddings = {}
    
    for main_label, categories in PREDEFINED_CATEGORIES.items():
        category_embeddings[main_label] = {}
        
        for category_name, phrases in categories.items():
            # Combine all phrases for this category
            combined_text = " ".join(phrases)
            embedding = model.encode([combined_text], normalize_embeddings=True)[0]
            category_embeddings[main_label][category_name] = embedding
    
    return category_embeddings

def fetch_posts_to_assign(cur, limit=None):
    """Fetch posts that need subcategory assignment"""
    sql = """
        SELECT e.post_id, e.main_label, e.embedding::text,
               COALESCE(p.title,'') || E'\n' || COALESCE(p.selftext,'') AS text
        FROM post_enriched e
        JOIN reddit_posts p ON p.id = e.post_id
        WHERE e.main_label IS NOT NULL
          AND e.embedding IS NOT NULL
          AND e.subtype_name IS NULL
    """
    if limit:
        sql += " LIMIT %s"
        cur.execute(sql, (limit,))
    else:
        cur.execute(sql)
    return cur.fetchall()

def assign_subcategory(post_embedding, post_text, main_label, category_embeddings, model):
    """Assign subcategory based on semantic similarity"""
    if main_label not in category_embeddings:
        return "Other"
    
    post_emb = parse_pgvector(post_embedding)
    post_emb = post_emb / (np.linalg.norm(post_emb) + 1e-12)
    
    categories = category_embeddings[main_label]
    best_category = "Other"
    best_similarity = 0.0
    
    for category_name, category_embedding in categories.items():
        # Calculate cosine similarity
        similarity = np.dot(post_emb, category_embedding)
        
        if similarity > best_similarity:
            best_similarity = similarity
            best_category = category_name
    
    # Only assign if similarity is above threshold
    if best_similarity >= SIM_THRESHOLD:
        return best_category
    else:
        return "Other"

def assign_batch(rows, category_embeddings, model):
    """Process a batch of posts and assign subcategories"""
    updates = []  # (subtype_name, post_id)
    
    for post_id, main_label, embedding_txt, post_text in rows:
        subcategory = assign_subcategory(embedding_txt, post_text, main_label, category_embeddings, model)
        updates.append((subcategory, post_id))
    
    return updates

def upsert_assignments(cur, updates):
    """Update post_enriched with assigned subcategories"""
    cur.executemany("""
        UPDATE post_enriched
        SET subtype_name = %s,
            cluster_id = NULL  -- Clear cluster_id since we're not using clusters
        WHERE post_id = %s
    """, updates)

def main(limit=None):
    print("Loading embedding model...")
    model = SentenceTransformer(EMBED_MODEL)
    
    print("Creating category embeddings...")
    category_embeddings = create_category_embeddings(model)
    
    total = 0
    with get_db() as conn, conn.cursor() as cur:
        rows = fetch_posts_to_assign(cur, limit=limit)
        if not rows:
            print("No posts need subcategory assignment.")
            return

        print(f"Assigning subcategories to {len(rows)} posts...")
        for i in range(0, len(rows), BATCH_SIZE):
            batch = rows[i:i+BATCH_SIZE]
            updates = assign_batch(batch, category_embeddings, model)
            if updates:
                upsert_assignments(cur, updates)
                total += len(updates)
                print(f"Assigned {total}/{len(rows)} posts so far...")

        conn.commit()
    print(f"Assigned subcategories to {total} post(s).")

if __name__ == "__main__":
    main()
