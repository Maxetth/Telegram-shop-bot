import sqlite3
import os

from datetime import datetime

DATABASE_PATH = os.getenv("DATABASE.PATH", "users.db")


def create_database():
    conn = sqlite3.connect("DATABASE.PATH")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            registration_date TEXT
        )
    """)

    conn.commit()
    conn.close()


def register_user(user_id, username, first_name, last_name):
    conn = sqlite3.connect("DATABASE.PATH")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id FROM users WHERE user_id = ?",
        (user_id,)
    )

    existing_user = cursor.fetchone()

    if existing_user is None:
        cursor.execute("""
            INSERT INTO users (
                user_id,
                username,
                first_name,
                last_name,
                registration_date
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            username,
            first_name,
            last_name,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        is_new_user = True
    else:
        is_new_user = False

    conn.close()
    return is_new_user

def get_user(user_id):
    conn = sqlite3.connect("DATABASE.PATH")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT user_id, username, first_name, last_name, registration_date
        FROM users
        WHERE user_id = ?
        """,
        (user_id,)
    )

    user_data = cursor.fetchone()

    conn.close()
    return user_data