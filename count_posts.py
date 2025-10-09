from etl.db import get_connection


def main() -> None:
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            # Total count
            cur.execute("SELECT COUNT(*) FROM reddit_posts")
            total_count = cur.fetchone()[0]
            print(f"Total posts: {total_count}")
            print()
            
            # Count by subreddit
            cur.execute("""
                SELECT subreddit, COUNT(*) as count 
                FROM reddit_posts 
                GROUP BY subreddit 
                ORDER BY count DESC
            """)
            subreddit_counts = cur.fetchall()
            
            print("Posts by subreddit:")
            for subreddit, count in subreddit_counts:
                print(f"  r/{subreddit}: {count}")
                
    finally:
        conn.close()


if __name__ == "__main__":
    main()




