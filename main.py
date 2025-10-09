from flows.prefect_flow import reddit_daily_etl


def main():
    print("Starting Reddit ETL for payment services subreddits...")
    print("Processing: r/paypal, r/CashApp, r/venmo, r/zelle")
    reddit_daily_etl()
    print("ETL completed!")


if __name__ == "__main__":
    main()
