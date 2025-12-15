from typing import Any, List, Optional
from shs_registration.db import connection


class BaseModel:
    def __init__(self, connection_provider=connection.get_connection):
        # connection_provider should be a callable that returns a new DB connection
        self._get_conn = connection_provider

    def _execute(self, query: str, params: Optional[tuple] = None) -> int:
        conn = self._get_conn()
        try:
            cur = conn.cursor()
            cur.execute(query, params or ())
            lastrowid = cur.lastrowid
            cur.close()
            conn.close()
            return lastrowid
        finally:
            try:
                cur.close()
            except Exception:
                pass
            try:
                conn.close()
            except Exception:
                pass

    def _fetchone(self, query: str, params: Optional[tuple] = None) -> Optional[dict]:
        conn = self._get_conn()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(query, params or ())
            row = cur.fetchone()
            cur.close()
            conn.close()
            return row
        finally:
            try:
                cur.close()
            except Exception:
                pass
            try:
                conn.close()
            except Exception:
                pass

    def _fetchall(self, query: str, params: Optional[tuple] = None) -> List[dict]:
        conn = self._get_conn()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(query, params or ())
            rows = cur.fetchall()
            cur.close()
            conn.close()
            return rows
        finally:
            try:
                cur.close()
            except Exception:
                pass
            try:
                conn.close()
            except Exception:
                pass

