from __future__ import annotations

from datetime import datetime
from typing import Optional, Tuple

from .db import get_connection


def read_watermark(source: str) -> Optional[Tuple[datetime, str]]:
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                "SELECT last_created_utc, last_id FROM etl_watermark WHERE source = %s",
                (source,),
            )
            row = cur.fetchone()
            if not row:
                return None
            return row[0], row[1]
    finally:
        conn.close()


def upsert_watermark(source: str, last_created_utc: datetime, last_id: str) -> None:
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO etl_watermark (source, last_created_utc, last_id)
                VALUES (%s, %s, %s)
                ON CONFLICT (source) DO UPDATE SET
                  last_created_utc = EXCLUDED.last_created_utc,
                  last_id = EXCLUDED.last_id,
                  updated_at = NOW()
                """,
                (source, last_created_utc, last_id),
            )
    finally:
        conn.close()



