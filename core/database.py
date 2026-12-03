import os

import mysql.connector


def get_connection():
    try:
        return mysql.connector.connect(
            host=os.environ.get("DB_HOST"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD"),
            database=os.environ.get("DB_NAME"),
        )
    except mysql.connector.Error:
        print("Database connection failed. Check the MySQL service and connection settings.")
        return None
