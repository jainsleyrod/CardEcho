#!/usr/bin/env python3
"""
Check subcategories for each subreddit
"""
import os
import psycopg2
from dotenv import load_dotenv
from collections import defaultdict

load_dotenv()

def get_db_connection():
    """Get database connection"""
    try:
        return psycopg2.connect(os.environ["SUPABASE_DB_URL"])
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def check_subcategories_by_subreddit():
    """Check subcategories for each subreddit"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        with conn.cursor() as cur:
            # Get all subreddits
            cur.execute("""
                SELECT DISTINCT LOWER(subreddit) as subreddit
                FROM reddit_posts
                ORDER BY subreddit
            """)
            subreddits = [row[0] for row in cur.fetchall()]
            
            print("=" * 80)
            print("SUBCATEGORIES BY SUBREDDIT")
            print("=" * 80)
            
            for subreddit in subreddits:
                print(f"\n📊 {subreddit.upper()}")
                print("-" * 40)
                
                # Get main labels distribution
                cur.execute("""
                    SELECT 
                        e.main_label,
                        COUNT(*) as count,
                        ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1) as percentage
                    FROM reddit_posts p
                    JOIN post_enriched e ON e.post_id = p.id
                    WHERE LOWER(p.subreddit) = %s
                    GROUP BY e.main_label
                    ORDER BY count DESC
                """, (subreddit,))
                
                main_labels = cur.fetchall()
                print("Main Labels:")
                for label, count, percentage in main_labels:
                    print(f"  {label:12} | {count:5} posts | {percentage:5.1f}%")
                
                # Get top subcategories for questions
                cur.execute("""
                    SELECT 
                        e.subtype_name,
                        COUNT(*) as count
                    FROM reddit_posts p
                    JOIN post_enriched e ON e.post_id = p.id
                    WHERE LOWER(p.subreddit) = %s 
                      AND e.main_label = 'question'
                      AND e.subtype_name IS NOT NULL
                    GROUP BY e.subtype_name
                    ORDER BY count DESC
                    LIMIT 10
                """, (subreddit,))
                
                question_subtypes = cur.fetchall()
                if question_subtypes:
                    print("\nTop Question Subcategories:")
                    for subtype, count in question_subtypes:
                        print(f"  {subtype:25} | {count:4} posts")
                
                # Get top subcategories for complaints
                cur.execute("""
                    SELECT 
                        e.subtype_name,
                        COUNT(*) as count
                    FROM reddit_posts p
                    JOIN post_enriched e ON e.post_id = p.id
                    WHERE LOWER(p.subreddit) = %s 
                      AND e.main_label = 'complaint'
                      AND e.subtype_name IS NOT NULL
                    GROUP BY e.subtype_name
                    ORDER BY count DESC
                    LIMIT 10
                """, (subreddit,))
                
                complaint_subtypes = cur.fetchall()
                if complaint_subtypes:
                    print("\nTop Complaint Subcategories:")
                    for subtype, count in complaint_subtypes:
                        print(f"  {subtype:25} | {count:4} posts")
                
                # Get sentiment stats
                cur.execute("""
                    SELECT 
                        ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment,
                        MIN(e.sentiment_score) as min_sentiment,
                        MAX(e.sentiment_score) as max_sentiment,
                        COUNT(*) as total_posts
                    FROM reddit_posts p
                    JOIN post_enriched e ON e.post_id = p.id
                    WHERE LOWER(p.subreddit) = %s 
                      AND e.sentiment_score IS NOT NULL
                """, (subreddit,))
                
                sentiment_stats = cur.fetchone()
                if sentiment_stats:
                    avg_sent, min_sent, max_sent, total = sentiment_stats
                    print(f"\nSentiment Stats:")
                    print(f"  Average: {avg_sent}")
                    print(f"  Range:   {min_sent} to {max_sent}")
                    print(f"  Total:   {total} posts")
                
                print("\n" + "=" * 80)
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

def check_subcategories_summary():
    """Get a summary of all subcategories across all subreddits"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        with conn.cursor() as cur:
            print("\n" + "=" * 80)
            print("SUBCATEGORIES SUMMARY")
            print("=" * 80)
            
            # Get all unique subcategories
            cur.execute("""
                SELECT 
                    e.subtype_name,
                    e.main_label,
                    COUNT(*) as count,
                    COUNT(DISTINCT LOWER(p.subreddit)) as subreddit_count
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE e.subtype_name IS NOT NULL
                GROUP BY e.subtype_name, e.main_label
                ORDER BY count DESC
            """)
            
            subcategories = cur.fetchall()
            
            print(f"\nTotal unique subcategories: {len(subcategories)}")
            print("\nTop 20 Subcategories:")
            print("-" * 60)
            print(f"{'Subcategory':<30} | {'Type':<10} | {'Count':<6} | {'Subreddits'}")
            print("-" * 60)
            
            for subtype, main_label, count, subreddit_count in subcategories[:20]:
                print(f"{subtype:<30} | {main_label:<10} | {count:<6} | {subreddit_count}")
            
            # Get subcategories by subreddit
            cur.execute("""
                SELECT 
                    LOWER(p.subreddit) as subreddit,
                    COUNT(DISTINCT e.subtype_name) as unique_subcategories
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE e.subtype_name IS NOT NULL
                GROUP BY LOWER(p.subreddit)
                ORDER BY unique_subcategories DESC
            """)
            
            subreddit_subcategories = cur.fetchall()
            
            print(f"\nSubcategories per Subreddit:")
            print("-" * 40)
            for subreddit, count in subreddit_subcategories:
                print(f"{subreddit:<15} | {count:3} unique subcategories")
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

def check_missing_subcategories():
    """Check for posts without subcategories"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        with conn.cursor() as cur:
            print("\n" + "=" * 80)
            print("MISSING SUBCATEGORIES")
            print("=" * 80)
            
            # Check posts without subcategories
            cur.execute("""
                SELECT 
                    LOWER(p.subreddit) as subreddit,
                    e.main_label,
                    COUNT(*) as count
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE e.subtype_name IS NULL
                GROUP BY LOWER(p.subreddit), e.main_label
                ORDER BY count DESC
            """)
            
            missing_subcategories = cur.fetchall()
            
            if missing_subcategories:
                print("Posts without subcategories:")
                print("-" * 50)
                print(f"{'Subreddit':<15} | {'Type':<10} | {'Count'}")
                print("-" * 50)
                
                for subreddit, main_label, count in missing_subcategories:
                    print(f"{subreddit:<15} | {main_label:<10} | {count}")
            else:
                print("✅ All posts have subcategories!")
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("🔍 Checking subcategories for each subreddit...")
    check_subcategories_by_subreddit()
    check_subcategories_summary()
    check_missing_subcategories()
    print("\n✅ Analysis complete!")
