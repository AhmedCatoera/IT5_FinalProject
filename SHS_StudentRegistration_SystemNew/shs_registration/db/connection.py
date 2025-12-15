"""Simple MySQL connection helpers using mysql-connector-python"""
import mysql.connector
from mysql.connector import Error
from shs_registration.config import HOST, PORT, USER, PASSWORD, DATABASE


def get_connection():
    """Return a new MySQL connection. Caller must close it."""
    conn = mysql.connector.connect(
        host=HOST,
        port=PORT,
        user=USER,
        password=PASSWORD,
        database=DATABASE,
        autocommit=True,
    )
    return conn


def test_connection():
    """Test connection by running a simple SELECT 1."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        _ = cursor.fetchone()
        cursor.close()
        conn.close()
        return True, 'OK'
    except Error as e:
        return False, str(e)

