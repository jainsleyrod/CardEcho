from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
import psycopg2
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from urllib.parse import unquote

load_dotenv()

app = FastAPI(title="CardEcho Dashboard API", version="1.0.0")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    """Get database connection"""
    try:
        return psycopg2.connect(os.environ["SUPABASE_DB_URL"])
    except Exception as e:
        print(f"Database connection error: {e}")
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

@app.get("/")
async def root():
    return {"message": "CardEcho Dashboard API"}

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        with get_db() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
            return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}

@app.get("/api/timeframe")
async def get_timeframe():
    """Get the analysis timeframe - 6 months ago to 2 days ago"""
    from datetime import datetime, timedelta
    
    # Calculate date range: now-6months-2days to now-2days
    end_date = (datetime.now() - timedelta(days=2)).strftime('%d %b %Y')
    start_date = (datetime.now() - timedelta(days=180) - timedelta(days=2)).strftime('%d %b %Y')
    
    return {"timeframe": f"{start_date} - {end_date}"}

@app.get("/api/overview")
async def get_overview_data():
    """Get competitor analysis overview data"""
    with get_db() as conn, conn.cursor() as cur:
        # Platform metrics (sentiment + total posts)
        cur.execute("""
            SELECT 
                LOWER(p.subreddit) as platform,
                COUNT(*) as total_posts,
                ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment
            FROM reddit_posts p
            JOIN post_enriched e ON e.post_id = p.id
            WHERE e.sentiment_score IS NOT NULL
            GROUP BY LOWER(p.subreddit)
            ORDER BY platform
        """)
        platform_metrics = cur.fetchall()
        
        # Monthly trends data - last 3 months including current month
        cur.execute("""
            SELECT 
                DATE_TRUNC('month', p.created_utc) as month,
                LOWER(p.subreddit) as platform,
                COUNT(*) as post_count,
                ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment
            FROM reddit_posts p
            JOIN post_enriched e ON e.post_id = p.id
            WHERE e.sentiment_score IS NOT NULL
              AND p.created_utc >= DATE_TRUNC('month', NOW()) - INTERVAL '2 months'
            GROUP BY DATE_TRUNC('month', p.created_utc), LOWER(p.subreddit)
            ORDER BY month ASC
        """)
        monthly_data = cur.fetchall()
        
        # Top 6 question subtypes for radar
        cur.execute("""
            SELECT subtype_name, COUNT(*) as count
            FROM post_enriched
            WHERE main_label = 'question' AND subtype_name IS NOT NULL
            GROUP BY subtype_name
            ORDER BY count DESC
            LIMIT 6
        """)
        top_question_categories = [row[0] for row in cur.fetchall()]
        
        # Top 6 complaint subtypes for radar
        cur.execute("""
            SELECT subtype_name, COUNT(*) as count
            FROM post_enriched
            WHERE main_label = 'complaint' AND subtype_name IS NOT NULL
            GROUP BY subtype_name
            ORDER BY count DESC
            LIMIT 6
        """)
        top_complaint_categories = [row[0] for row in cur.fetchall()]
        
        # Radar data - question intensity (use actual top 6 subcategories)
        question_radar_data = []
        all_platforms = ['paypal', 'cashapp', 'venmo']
        
        for category in top_question_categories:
            radar_row = {"category": category}
            # Always include all platforms, even with 0 counts
            for platform in all_platforms:
                cur.execute("""
                    SELECT COUNT(*)
                    FROM reddit_posts p
                    JOIN post_enriched e ON e.post_id = p.id
                    WHERE LOWER(p.subreddit) = %s 
                      AND e.main_label = 'question' 
                      AND e.subtype_name = %s
                """, (platform, category))
                count = cur.fetchone()[0] or 0
                # Use correct capitalization for frontend
                platform_name = platform.title()
                if platform == 'paypal':
                    platform_name = 'PayPal'
                elif platform == 'cashapp':
                    platform_name = 'CashApp'
                radar_row[platform_name] = count
            question_radar_data.append(radar_row)
        
        # Radar data - complaint intensity (use actual top 6 subcategories)
        complaint_radar_data = []
        
        for category in top_complaint_categories:
            radar_row = {"category": category}
            # Always include all platforms, even with 0 counts
            for platform in all_platforms:
                cur.execute("""
                    SELECT COUNT(*)
                    FROM reddit_posts p
                    JOIN post_enriched e ON e.post_id = p.id
                    WHERE LOWER(p.subreddit) = %s 
                      AND e.main_label = 'complaint' 
                      AND e.subtype_name = %s
                """, (platform, category))
                count = cur.fetchone()[0] or 0
                # Use correct capitalization for frontend
                platform_name = platform.title()
                if platform == 'paypal':
                    platform_name = 'PayPal'
                elif platform == 'cashapp':
                    platform_name = 'CashApp'
                radar_row[platform_name] = count
            complaint_radar_data.append(radar_row)
    
    # Format platform metrics
    platform_colors = {
        'paypal': '#0070BA',
        'cashapp': '#00D632', 
        'venmo': '#F59E0B'
    }
    
    overview_metrics = {}
    for platform, total_posts, avg_sentiment in platform_metrics:
        overview_metrics[platform] = {
            "sentiment": float(avg_sentiment),
            "posts": total_posts,
            "color": platform_colors.get(platform, '#666666')
        }
    
    # Format monthly data
    monthly_formatted = {}
    for month, platform, post_count, sentiment in monthly_data:
        month_key = month.strftime('%Y-%m')
        if month_key not in monthly_formatted:
            monthly_formatted[month_key] = {"month": month.strftime('%b')}
        
        monthly_formatted[month_key][platform] = post_count
        monthly_formatted[month_key][f"{platform}Sent"] = float(sentiment)
    
    return {
        "overviewMetrics": overview_metrics,
        "monthlyData": list(monthly_formatted.values()),
        "questionIntensity": question_radar_data,
        "complaintIntensity": complaint_radar_data
    }

@app.get("/api/platform/{platform}")
async def get_platform_data(platform: str):
    """Get individual platform detailed data"""
    if platform not in ['paypal', 'cashapp', 'venmo']:
        raise HTTPException(status_code=400, detail="Invalid platform")
    
    try:
        with get_db() as conn, conn.cursor() as cur:
            # Platform overview metrics - simplified query
            cur.execute("""
                SELECT 
                    COUNT(*) as total_posts,
                    SUM(CASE WHEN e.main_label = 'question' THEN 1 ELSE 0 END) as total_questions,
                    SUM(CASE WHEN e.main_label = 'complaint' THEN 1 ELSE 0 END) as total_complaints,
                    ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE LOWER(p.subreddit) = %s AND e.sentiment_score IS NOT NULL
            """, (platform,))
            overview = cur.fetchone()
            
            # Simplified top questions - no complex subqueries
            cur.execute("""
                SELECT 
                    e.subtype_name,
                    COUNT(*) as frequency
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE LOWER(p.subreddit) = %s 
                  AND e.main_label = 'question' 
                  AND e.subtype_name IS NOT NULL
                GROUP BY e.subtype_name
                ORDER BY frequency DESC
                LIMIT 5
            """, (platform,))
            top_questions = []
            for i, (subtype, count) in enumerate(cur.fetchall(), 1):
                top_questions.append({
                    "rank": i,
                    "header": subtype,
                    "subtext": f"Top question category with {count} posts",
                    "count": count
                })
            
            # Simplified top complaints - no complex subqueries
            cur.execute("""
                SELECT 
                    e.subtype_name,
                    COUNT(*) as frequency
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE LOWER(p.subreddit) = %s 
                  AND e.main_label = 'complaint' 
                  AND e.subtype_name IS NOT NULL
                GROUP BY e.subtype_name
                ORDER BY frequency DESC
                LIMIT 5
            """, (platform,))
            top_complaints = []
            for i, (subtype, count) in enumerate(cur.fetchall(), 1):
                top_complaints.append({
                    "rank": i,
                    "header": subtype,
                    "subtext": f"Top complaint category with {count} posts",
                    "count": count
                })
            
            # Monthly trend data - last 3 months including current month
            cur.execute("""
                SELECT 
                    DATE_TRUNC('month', p.created_utc) as month,
                    COUNT(*) as post_count,
                    ROUND(AVG(e.sentiment_score)::numeric, 3) as avg_sentiment
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE LOWER(p.subreddit) = %s 
                  AND e.sentiment_score IS NOT NULL
                  AND p.created_utc >= DATE_TRUNC('month', NOW()) - INTERVAL '2 months'
                GROUP BY DATE_TRUNC('month', p.created_utc)
                ORDER BY month ASC
            """, (platform,))
            trend_data = []
            for month, post_count, sentiment in cur.fetchall():
                trend_data.append({
                    "month": month.strftime('%b'),
                    "sentiment": float(sentiment),
                    "posts": post_count
                })
        
        return {
            "totalQuestions": overview[1] or 0,
            "totalComplaints": overview[2] or 0,
            "avgSentiment": float(overview[3]) if overview[3] else -0.5,
            "questions": top_questions,
            "complaints": top_complaints,
            "trend": trend_data
        }
    except Exception as e:
        print(f"Error in platform endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/sample-posts/{platform}/{category}")
async def get_sample_posts(platform: str, category: str):
    """Get sample posts for a specific platform and category"""
    if platform not in ['paypal', 'cashapp', 'venmo']:
        raise HTTPException(status_code=400, detail="Invalid platform")
    
    # Decode the URL-encoded category name
    category = unquote(category)
    print(f"Sample posts request: platform={platform}, category='{category}'")
    
    try:
        with get_db() as conn, conn.cursor() as cur:
            # First, let's see what categories actually exist for this platform
            cur.execute("""
                SELECT DISTINCT e.subtype_name
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE LOWER(p.subreddit) = %s
                ORDER BY e.subtype_name
            """, (platform,))
            actual_categories = [row[0] for row in cur.fetchall()]
            print(f"Actual categories for {platform}: {actual_categories}")
            
            # Get top 5 posts by Reddit score for this category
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
            
            posts = []
            for title, permalink, score, sentiment, url in cur.fetchall():
                # Use the actual URL from the database if available, otherwise construct from permalink
                if url and url.startswith('http'):
                    post_url = url
                elif permalink:
                    post_url = f"https://reddit.com{permalink}"
                else:
                    post_url = f"https://reddit.com/r/{platform}"
                
                posts.append({
                    "title": title,
                    "url": post_url,
                    "sentiment": float(sentiment) if sentiment else 0.0,
                    "score": score or 0
                })
        
        return {"posts": posts}
    except Exception as e:
        print(f"Error in sample posts endpoint: {e}")
        return {"posts": []}

# Individual endpoints for common categories (no forward slashes)
@app.get("/api/sample-posts/{platform}/account-access")
async def get_account_access_posts(platform: str):
    """Get sample posts for Account Access category"""
    return await get_sample_posts(platform, "Account Access")

@app.get("/api/sample-posts/{platform}/money-holds")
async def get_money_holds_posts(platform: str):
    """Get sample posts for Money Holds category"""
    return await get_sample_posts(platform, "Money Holds")

@app.get("/api/sample-posts/{platform}/customer-support")
async def get_customer_support_posts(platform: str):
    """Get sample posts for Customer Support category"""
    return await get_sample_posts(platform, "Customer Support")

@app.get("/api/sample-posts/{platform}/verification")
async def get_verification_posts(platform: str):
    """Get sample posts for Verification category"""
    return await get_sample_posts(platform, "Verification")

@app.get("/api/sample-posts/{platform}/transfer-times")
async def get_transfer_times_posts(platform: str):
    """Get sample posts for Transfer Times category"""
    return await get_sample_posts(platform, "Transfer Times")

@app.get("/api/sample-posts/{platform}/fees-charges")
async def get_fees_charges_posts(platform: str):
    """Get sample posts for Fees & Charges category"""
    return await get_sample_posts(platform, "Fees & Charges")

@app.get("/api/sample-posts/{platform}/account-issues")
async def get_account_issues_posts(platform: str):
    """Get sample posts for Account Issues category"""
    return await get_sample_posts(platform, "Account Issues")

@app.get("/api/sample-posts/{platform}/transaction-problems")
async def get_transaction_problems_posts(platform: str):
    """Get sample posts for Transaction Problems category"""
    return await get_sample_posts(platform, "Transaction Problems")

@app.get("/api/sample-posts/{platform}/customer-service")
async def get_customer_service_posts(platform: str):
    """Get sample posts for Customer Service category"""
    return await get_sample_posts(platform, "Customer Service")

@app.get("/api/sample-posts/{platform}/security-fraud")
async def get_security_fraud_posts(platform: str):
    """Get sample posts for Security/Fraud category"""
    return await get_sample_posts(platform, "Security/Fraud")

@app.get("/api/sample-posts/{platform}/fees")
async def get_fees_posts(platform: str):
    """Get sample posts for Fees category"""
    return await get_sample_posts(platform, "Fees")

@app.get("/api/sample-posts/{platform}/transaction-issues")
async def get_transaction_issues_posts(platform: str):
    """Get sample posts for Transaction Issues category"""
    return await get_sample_posts(platform, "Transaction Issues")

@app.get("/api/debug/categories/{platform}")
async def debug_categories(platform: str):
    """Debug endpoint to see what categories actually exist in the database"""
    if platform not in ['paypal', 'cashapp', 'venmo']:
        raise HTTPException(status_code=400, detail="Invalid platform")
    
    try:
        with get_db() as conn, conn.cursor() as cur:
            # Get all categories for this platform
            cur.execute("""
                SELECT DISTINCT e.subtype_name, COUNT(*) as count
                FROM reddit_posts p
                JOIN post_enriched e ON e.post_id = p.id
                WHERE LOWER(p.subreddit) = %s AND e.subtype_name IS NOT NULL
                GROUP BY e.subtype_name
                ORDER BY count DESC
            """, (platform,))
            
            categories = []
            for subtype, count in cur.fetchall():
                categories.append({
                    "name": subtype,
                    "count": count
                })
            
            return {
                "platform": platform,
                "categories": categories
            }
    except Exception as e:
        print(f"Error in debug categories endpoint: {e}")
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
