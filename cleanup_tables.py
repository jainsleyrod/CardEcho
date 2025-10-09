import argparse
from typing import List

from etl.db import get_connection


def delete_table_rows(table_names: List[str]) -> None:
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                for table in table_names:
                    cur.execute(f"DELETE FROM {table}")
                    print(f"Deleted {cur.rowcount or 0} rows from {table}.")
    finally:
        conn.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Delete all rows from specified tables.")
    parser.add_argument(
        "--tables",
        nargs="+",
        default=["reddit_posts", "etl_watermark"],
        help="Table names to truncate (default: reddit_posts, etl_watermark). Example: --tables reddit_posts etl_watermark",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip confirmation prompt.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tables = args.tables
    if not args.yes:
        confirm = input(f"This will DELETE ALL ROWS from: {', '.join(tables)}. Type 'yes' to continue: ")
        if confirm.strip().lower() != "yes":
            print("Aborted.")
            return
    delete_table_rows(tables)
    print("Done.")


if __name__ == "__main__":
    main()




