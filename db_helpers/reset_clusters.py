import os
from dotenv import load_dotenv
import psycopg2


def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])


def truncate_clusters(cur):
    # Prefer TRUNCATE for speed and to reset the identity sequence
    cur.execute("TRUNCATE TABLE clusters RESTART IDENTITY;")


def delete_clusters_fallback(cur):
    # Fallback if TRUNCATE isn't allowed
    cur.execute("DELETE FROM clusters;")
    return cur.rowcount


def main():
    with get_db() as conn, conn.cursor() as cur:
        print("Resetting clusters table (truncate + restart identity)...")
        try:
            truncate_clusters(cur)
            conn.commit()
            print("Done. Table truncated and identity restarted.")
        except Exception as e:
            print(f"TRUNCATE failed ({e}); attempting DELETE fallback...")
            conn.rollback()
            deleted = delete_clusters_fallback(cur)
            conn.commit()
            print(f"Done. Rows deleted: {deleted}")


if __name__ == "__main__":
    main()


