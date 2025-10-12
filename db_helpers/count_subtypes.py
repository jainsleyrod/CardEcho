import os
from dotenv import load_dotenv
import psycopg2


def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])


def fetch_subtype_counts(cur):
    cur.execute(
        """
        SELECT COALESCE(subtype_name, '(null)') AS subtype,
               COUNT(*) AS cnt
        FROM post_enriched
        GROUP BY COALESCE(subtype_name, '(null)')
        ORDER BY cnt DESC, subtype;
        """
    )
    return cur.fetchall()  # [(subtype, cnt), ...]


def main():
    with get_db() as conn, conn.cursor() as cur:
        rows = fetch_subtype_counts(cur)

        total = sum(cnt for _subtype, cnt in rows)
        
        print("Counts by subtype_name:")
        print("-" * 40)
        for subtype, cnt in rows:
            pct = (cnt / total * 100.0) if total else 0.0
            print(f"  {subtype:30s} : {cnt:6d}  ({pct:5.1f}%)")

        print(f"\nTotal posts: {total}")
        
        # Quick summary by main_label
        print("\nBreakdown by main_label:")
        print("-" * 40)
        cur.execute("""
            SELECT e.main_label, 
                   COALESCE(e.subtype_name, '(null)') AS subtype,
                   COUNT(*) AS cnt
            FROM post_enriched e
            WHERE e.main_label IS NOT NULL
            GROUP BY e.main_label, COALESCE(e.subtype_name, '(null)')
            ORDER BY e.main_label, cnt DESC
        """)
        
        current_label = None
        for main_label, subtype, cnt in cur.fetchall():
            if main_label != current_label:
                print(f"\n{main_label.upper()}:")
                current_label = main_label
            print(f"  {subtype:25s} : {cnt:4d}")


if __name__ == "__main__":
    main()
