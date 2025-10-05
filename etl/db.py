import os
import psycopg2
from dotenv import load_dotenv


def get_connection():
    load_dotenv()
    db_url = os.environ.get("SUPABASE_DB_URL")
    if not db_url:
        raise RuntimeError("SUPABASE_DB_URL not set in environment.")
    return psycopg2.connect(db_url)



