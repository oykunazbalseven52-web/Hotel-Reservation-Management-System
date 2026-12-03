import os

import mysql.connector


def get_connection():
    if not os.environ.get("DB_NAME"):
        print("Database connection failed: DB_NAME is not set. Set DB_HOST, DB_USER, DB_PASSWORD and DB_NAME.")
        return None
    try:
        conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD"),
            database=os.environ.get("DB_NAME"),
        )
        # Each SELECT sees the latest committed data (also changes made in MySQL Workbench).
        cursor = conn.cursor()
        cursor.execute("SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED")
        cursor.close()
        return conn
    except mysql.connector.Error as err:
        print("Database connection failed:", err)
        return None
