import os
from dotenv import load_dotenv
import praw


def main():
    load_dotenv()
    client_id = os.getenv('REDDIT_CLIENT_ID')
    client_secret = os.getenv('REDDIT_CLIENT_SECRET')
    user_agent = os.getenv('REDDIT_USER_AGENT')

    if not all([client_id, client_secret, user_agent]):
        return

    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
        read_only=True
    )

    # Test scraping from the new subreddits
    subreddits_to_test = ['paypal', 'CashApp', 'venmo', 'zelle']
    
    for subreddit_name in subreddits_to_test:
        print(f"\n=== Testing r/{subreddit_name} ===")
        subreddit = reddit.subreddit(subreddit_name)
        for post in subreddit.new(limit=1):
            try:
                keys = sorted(vars(post).keys())
            except Exception:
                keys = []
            print(f"Available fields: {', '.join(keys)}")
            print(f"Sample post title: {post.title[:100]}...")
            break


if __name__ == "__main__":
    main()