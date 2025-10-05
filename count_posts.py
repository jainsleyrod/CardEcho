from etl.db import get_connection


def main() -> None:
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM reddit_posts")
            count = cur.fetchone()[0]
            print(count)
    finally:
        conn.close()


if __name__ == "__main__":
    main()


