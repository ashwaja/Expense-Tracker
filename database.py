"""Database connection and query helpers."""
from contextlib import contextmanager
import mysql.connector
from mysql.connector import Error

from config import DB_CONFIG


def get_connection():
    """Create a new MySQL connection or return None when unavailable."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error:
        return None


@contextmanager
def database_cursor(dictionary=False):
    """Yield a cursor and always close its connection safely."""
    connection = get_connection()
    if connection is None:
        raise ConnectionError("Could not connect to MySQL. Check your database settings.")
    cursor = connection.cursor(dictionary=dictionary)
    try:
        yield connection, cursor
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def close_connection(connection):
    if connection and connection.is_connected():
        connection.close()
