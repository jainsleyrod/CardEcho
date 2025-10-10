import os
from dotenv import load_dotenv
import psycopg2


def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])


def fetch_label_counts(cur):
    cur.execute(
        """
        SELECT COALESCE(main_label, '(null)') AS label,
               COUNT(*) AS cnt
        FROM post_enriched
        GROUP BY COALESCE(main_label, '(null)')
        ORDER BY label;
        """
    )
    return cur.fetchall()  # [(label, cnt), ...]


def main():
    with get_db() as conn, conn.cursor() as cur:
        rows = fetch_label_counts(cur)

        total = sum(cnt for _label, cnt in rows)
        label_to_count = {label: cnt for label, cnt in rows}

        print("Counts by main_label:")
        for label, cnt in rows:
            pct = (cnt / total * 100.0) if total else 0.0
            print(f"  {label:10s} : {cnt:6d}  ({pct:5.1f}%)")

        print("\nQuick summary:")
        complaints = label_to_count.get("complaint", 0)
        questions = label_to_count.get("question", 0)
        nulls = label_to_count.get("(null)", 0)
        print(f"  complaints : {complaints}")
        print(f"  questions  : {questions}")
        print(f"  null       : {nulls}")
        print(f"  total      : {total}")


if __name__ == "__main__":
    main()


