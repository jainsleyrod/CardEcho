#!/usr/bin/env python3
"""
Test sample posts endpoint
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

def test_sample_posts():
    """Test what the sample posts endpoint should return"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        with conn.cursor() as cur:
            print("=" * 80)
            print("TESTING SAMPLE POSTS")
            print("=" * 80)
            
            # Test with a few categories
            test_cases = [
                ('paypal', 'General Advice / Comparison'),
                ('cashapp', 'How-To / Usage Questions'),
                ('venmo', 'Security / Fraud Concerns'),
                ('paypal', 'Unauthorized Transactions / Fraud'),
                ('cashapp', 'Refund Issues')
            ]
            
            for platform, category in test_cases:
                print(f"\n🔍 Testing {platform} - {category}")
                print("-" * 60)
                
                # This is the exact query from the backend
                cur.execute("""
                    SELECT 
                        p.title,
                        p.permalink,
                        p.score,
                        e.sentiment_score,
                        p.url
                    FROM reddit_posts p
                    JOIN post_enriched e ON e.post_id = p.id
                    WHERE LOWER(p.subreddit) = %s 
                      AND e.subtype_name = %s
                      AND p.score IS NOT NULL
                    ORDER BY p.score DESC
                    LIMIT 5
                """, (platform, category))
                
                results = cur.fetchall()
                print(f"Found {len(results)} posts")
                
                if results:
                    for i, (title, permalink, score, sentiment, url) in enumerate(results, 1):
                        print(f"  {i}. Score: {score}, Sentiment: {sentiment}")
                        print(f"     Title: {title[:80]}...")
                        print(f"     URL: {url or f'https://reddit.com{permalink}'}")
                else:
                    print("  ❌ No posts found!")
                    
                    # Let's check if the category exists at all
                    cur.execute("""
                        SELECT COUNT(*)
                        FROM reddit_posts p
                        JOIN post_enriched e ON e.post_id = p.id
                        WHERE LOWER(p.subreddit) = %s 
                          AND e.subtype_name = %s
                    """, (platform, category))
                    
                    total_count = cur.fetchone()[0]
                    print(f"  Total posts with this subtype: {total_count}")
                    
                    # Check what subtypes actually exist for this platform
                    cur.execute("""
                        SELECT e.subtype_name, COUNT(*)
                        FROM reddit_posts p
                        JOIN post_enriched e ON e.post_id = p.id
                        WHERE LOWER(p.subreddit) = %s 
                          AND e.main_label = 'question'
                          AND e.subtype_name IS NOT NULL
                        GROUP BY e.subtype_name
                        ORDER BY COUNT(*) DESC
                        LIMIT 5
                    """, (platform,))
                    
                    actual_subtypes = cur.fetchall()
                    print(f"  Actual question subtypes for {platform}:")
                    for subtype, count in actual_subtypes:
                        print(f"    - {subtype}: {count} posts")
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("🔍 Testing sample posts...")
    test_sample_posts()
    print("\n✅ Test complete!")
