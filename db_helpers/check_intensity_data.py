#!/usr/bin/env python3
"""
Check intensity data for radar charts
"""
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    """Get database connection"""
    try:
        return psycopg2.connect(os.environ["SUPABASE_DB_URL"])
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def check_intensity_data():
    """Check what data exists for intensity charts"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        with conn.cursor() as cur:
            print("=" * 80)
            print("INTENSITY DATA CHECK")
            print("=" * 80)
            
            # Check what subreddits exist
            cur.execute("""
                SELECT DISTINCT LOWER(subreddit) as subreddit, COUNT(*) as post_count
                FROM reddit_posts
                GROUP BY LOWER(subreddit)
                ORDER BY post_count DESC
            """)
            subreddits = cur.fetchall()
            
            print("\n📊 SUBREDDITS IN DATABASE:")
            print("-" * 40)
            for subreddit, count in subreddits:
                print(f"{subreddit:<15} | {count:5} posts")
            
            # Check what main labels exist
            cur.execute("""
                SELECT 
                    LOWER(p.subreddit) as subreddit,
                    e.main_label,
                    COUNT(*) as count
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                GROUP BY LOWER(p.subreddit), e.main_label
                ORDER BY subreddit, count DESC
            """)
            main_labels = cur.fetchall()
            
            print("\n📊 MAIN LABELS BY SUBREDDIT:")
            print("-" * 50)
            print(f"{'Subreddit':<15} | {'Label':<10} | {'Count'}")
            print("-" * 50)
            for subreddit, label, count in main_labels:
                print(f"{subreddit:<15} | {label:<10} | {count}")
            
            # Check what subtypes exist
            cur.execute("""
                SELECT 
                    LOWER(p.subreddit) as subreddit,
                    e.main_label,
                    e.subtype_name,
                    COUNT(*) as count
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE e.subtype_name IS NOT NULL
                GROUP BY LOWER(p.subreddit), e.main_label, e.subtype_name
                ORDER BY subreddit, main_label, count DESC
            """)
            subtypes = cur.fetchall()
            
            print("\n📊 TOP SUBCATEGORIES BY SUBREDDIT:")
            print("-" * 70)
            print(f"{'Subreddit':<15} | {'Type':<10} | {'Subcategory':<25} | {'Count'}")
            print("-" * 70)
            
            current_subreddit = None
            for subreddit, main_label, subtype, count in subtypes:
                if subreddit != current_subreddit:
                    current_subreddit = subreddit
                    print()
                print(f"{subreddit:<15} | {main_label:<10} | {subtype:<25} | {count}")
            
            # Check the exact query used in the backend
            print("\n📊 TESTING BACKEND QUERIES:")
            print("-" * 50)
            
            all_platforms = ['paypal', 'cashapp', 'venmo']
            
            # Test question subtypes query
            cur.execute("""
                SELECT subtype_name, COUNT(*) as count
                FROM post_enriched
                WHERE main_label = 'question' AND subtype_name IS NOT NULL
                GROUP BY subtype_name
                ORDER BY count DESC
                LIMIT 6
            """)
            top_question_categories = [row[0] for row in cur.fetchall()]
            
            print(f"\nTop 6 Question Categories: {top_question_categories}")
            
            # Test each platform for question categories
            for platform in all_platforms:
                print(f"\n{platform.upper()} Question Categories:")
                for category in top_question_categories:
                    cur.execute("""
                        SELECT COUNT(*)
                        FROM reddit_posts p
                        JOIN post_enriched e ON e.post_id = p.id
                        WHERE LOWER(p.subreddit) = %s 
                          AND e.main_label = 'question' 
                          AND e.subtype_name = %s
                    """, (platform, category))
                    count = cur.fetchone()[0] or 0
                    print(f"  {category:<25} | {count:3} posts")
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("🔍 Checking intensity data...")
    check_intensity_data()
    print("\n✅ Analysis complete!")
