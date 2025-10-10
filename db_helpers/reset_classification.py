import os
from dotenv import load_dotenv
import psycopg2


def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])


def reset_main_label_and_embedding(cur):
    cur.execute(
        """
        UPDATE post_enriched
        SET main_label = NULL,
            embedding  = NULL;
        """
    )
    return cur.rowcount


def main():
    with get_db() as conn, conn.cursor() as cur:
        print("Resetting main_label and embedding to NULL for all rows in post_enriched...")
        affected = reset_main_label_and_embedding(cur)
        conn.commit()
        print(f"Done. Rows updated: {affected}")


if __name__ == "__main__":
    main()


