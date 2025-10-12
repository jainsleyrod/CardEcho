import os
from dotenv import load_dotenv
import psycopg2


def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])


def reset_subtype_name(cur):
    cur.execute(
        """
        UPDATE post_enriched
        SET subtype_name = NULL;
        """
    )
    return cur.rowcount


def main():
    with get_db() as conn, conn.cursor() as cur:
        print("Resetting subtype_name to NULL for all rows in post_enriched...")
        affected = reset_subtype_name(cur)
        conn.commit()
        print(f"Done. Rows updated: {affected}")


if __name__ == "__main__":
    main()
