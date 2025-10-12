import os
from dotenv import load_dotenv
import psycopg2
from datetime import datetime, timedelta


def get_db():
    load_dotenv()
    return psycopg2.connect(os.environ["SUPABASE_DB_URL"])


def check_basic_data(cur):
    """Check basic post counts and data availability"""
    print("=== BASIC DATA CHECK ===")
    
    # Total posts by subreddit
    cur.execute("""
        SELECT subreddit, COUNT(*) as total_posts
        FROM reddit_posts
        GROUP BY subreddit
        ORDER BY total_posts DESC
    """)
    subreddit_counts = cur.fetchall()
    print("Posts by subreddit:")
    for subreddit, count in subreddit_counts:
        print(f"  r/{subreddit}: {count:,} posts")
    
    # Date range
    cur.execute("""
        SELECT MIN(created_utc) as earliest, MAX(created_utc) as latest
        FROM reddit_posts
    """)
    date_range = cur.fetchone()
    print(f"\nDate range: {date_range[0]} to {date_range[1]}")
    
    # Posts with enrichment data
    cur.execute("""
        SELECT 
            COUNT(*) as total_enriched,
            COUNT(sentiment_score) as with_sentiment,
            COUNT(main_label) as with_main_label,
            COUNT(subtype_name) as with_subtype,
            COUNT(embedding) as with_embedding
        FROM post_enriched
    """)
    enrichment_stats = cur.fetchone()
    print(f"\nEnrichment stats:")
    print(f"  Total enriched posts: {enrichment_stats[0]:,}")
    print(f"  With sentiment: {enrichment_stats[1]:,}")
    print(f"  With main_label: {enrichment_stats[2]:,}")
    print(f"  With subtype_name: {enrichment_stats[3]:,}")
    print(f"  With embedding: {enrichment_stats[4]:,}")


def check_sentiment_data(cur):
    """Check sentiment scores by platform"""
    print("\n=== SENTIMENT DATA CHECK ===")
    
    cur.execute("""
        SELECT 
            p.subreddit,
            COUNT(*) as total_posts,
            ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment,
            ROUND(MIN(e.sentiment_score)::numeric, 3) as min_sentiment,
            ROUND(MAX(e.sentiment_score)::numeric, 3) as max_sentiment
        FROM reddit_posts p
        JOIN post_enriched e ON e.post_id = p.id
        WHERE e.sentiment_score IS NOT NULL
        GROUP BY p.subreddit
        ORDER BY p.subreddit
    """)
    sentiment_data = cur.fetchall()
    
    for subreddit, total, avg_sent, min_sent, max_sent in sentiment_data:
        print(f"{subreddit}: {total:,} posts, avg sentiment: {avg_sent}")


def check_monthly_trends(cur):
    """Check monthly trends data"""
    print("\n=== MONTHLY TRENDS CHECK ===")
    
    cur.execute("""
        SELECT 
            DATE_TRUNC('month', p.created_utc) as month,
            p.subreddit,
            COUNT(*) as post_count,
            ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment
        FROM reddit_posts p
        JOIN post_enriched e ON e.post_id = p.id
        WHERE e.sentiment_score IS NOT NULL
        GROUP BY DATE_TRUNC('month', p.created_utc), p.subreddit
        ORDER BY month DESC, p.subreddit
        LIMIT 20
    """)
    monthly_data = cur.fetchall()
    
    print("Recent monthly data (last 20 records):")
    for month, subreddit, count, sentiment in monthly_data:
        month_str = month.strftime('%Y-%m')
        print(f"  {month_str} {subreddit}: {count} posts, sentiment: {sentiment}")


def check_categories(cur):
    """Check main_label and subtype_name distributions"""
    print("\n=== CATEGORY DATA CHECK ===")
    
    # Main labels
    cur.execute("""
        SELECT main_label, COUNT(*) as count
        FROM post_enriched
        WHERE main_label IS NOT NULL
        GROUP BY main_label
        ORDER BY count DESC
    """)
    main_labels = cur.fetchall()
    print("Main labels:")
    for label, count in main_labels:
        print(f"  {label}: {count:,} posts")
    
    # Subtypes by main label
    cur.execute("""
        SELECT 
            main_label,
            subtype_name,
            COUNT(*) as count
        FROM post_enriched
        WHERE main_label IS NOT NULL AND subtype_name IS NOT NULL
        GROUP BY main_label, subtype_name
        ORDER BY main_label, count DESC
    """)
    subtypes = cur.fetchall()
    print(f"\nTop subtypes by main_label:")
    current_label = None
    for main_label, subtype, count in subtypes[:20]:  # Show top 20
        if main_label != current_label:
            print(f"\n{main_label.upper()}:")
            current_label = main_label
        print(f"  {subtype}: {count:,}")


def check_platform_specific_data(cur):
    """Check data for each platform (PayPal, CashApp, Venmo)"""
    print("\n=== PLATFORM-SPECIFIC DATA CHECK ===")
    
    platforms = ['paypal', 'cashapp', 'venmo']
    
    for platform in platforms:
        print(f"\n{platform.upper()}:")
        
        # Total posts and sentiment
        cur.execute("""
            SELECT 
                COUNT(*) as total_posts,
                COUNT(e.post_id) as enriched_posts,
                ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment
            FROM reddit_posts p
            LEFT JOIN post_enriched e ON e.post_id = p.id
            WHERE LOWER(p.subreddit) = %s
        """, (platform,))
        stats = cur.fetchone()
        
        print(f"  Total posts: {stats[0]:,}")
        print(f"  Enriched posts: {stats[1]:,}")
        print(f"  Avg sentiment: {stats[2]}")
        
        # Questions vs Complaints
        cur.execute("""
            SELECT 
                main_label,
                COUNT(*) as count
            FROM reddit_posts p
            JOIN post_enriched e ON e.post_id = p.id
            WHERE LOWER(p.subreddit) = %s AND e.main_label IS NOT NULL
            GROUP BY main_label
            ORDER BY count DESC
        """, (platform,))
        qc_counts = cur.fetchall()
        
        for label, count in qc_counts:
            print(f"  {label}: {count:,}")


def check_sample_posts(cur):
    """Check if we have sample posts for categories"""
    print("\n=== SAMPLE POSTS CHECK ===")
    
    # Get some sample posts for each platform
    for platform in ['paypal', 'cashapp', 'venmo']:
        print(f"\n{platform.upper()} sample posts:")
        cur.execute("""
            SELECT 
                p.title,
                p.subreddit,
                e.sentiment_score,
                e.main_label,
                e.subtype_name
            FROM reddit_posts p
            JOIN post_enriched e ON e.post_id = p.id
            WHERE LOWER(p.subreddit) = %s
            ORDER BY p.created_utc DESC
            LIMIT 3
        """, (platform,))
        samples = cur.fetchall()
        
        for title, subreddit, sentiment, main_label, subtype in samples:
            title_short = title[:60] + "..." if len(title) > 60 else title
            print(f"  '{title_short}'")
            print(f"    Sentiment: {sentiment}, Label: {main_label}, Subtype: {subtype}")


def main():
    print("Checking database data for dashboard compatibility...\n")
    
    with get_db() as conn, conn.cursor() as cur:
        check_basic_data(cur)
        check_sentiment_data(cur)
        check_monthly_trends(cur)
        check_categories(cur)
        check_platform_specific_data(cur)
        check_sample_posts(cur)
    
    print("\n" + "="*60)
    print("DASHBOARD DATA REQUIREMENTS vs ACTUAL DATA:")
    print("="*60)
    print("\nDashboard expects:")
    print("✓ Monthly trends (posts + sentiment by month)")
    print("✓ Platform-specific data (PayPal, CashApp, Venmo)")
    print("✓ Questions vs Complaints breakdown")
    print("✓ Category distributions")
    print("✓ Sample posts with sentiment scores")
    print("\nCheck the output above to see if your data matches these requirements.")


if __name__ == "__main__":
    main()
