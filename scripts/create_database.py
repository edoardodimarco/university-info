import sqlite3
import os

from data.courses import COURSES

DATABASE_PATH = "database/university.db"


def create_database():
    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cfu INTEGER NOT NULL,
            year INTEGER NOT NULL,
            semester INTEGER NOT NULL,
            track TEXT NOT NULL
        )
    """)

    cursor.executemany("""
        INSERT INTO courses (name, cfu, year, semester, track)
        VALUES (?, ?, ?, ?, ?)
    """, COURSES)

    connection.commit()
    connection.close()

    print("Database created successfully.")


if __name__ == "__main__":
    create_database()
