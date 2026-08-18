import sqlite3

from data.courses import COURSES

DATABASE_PATH = "database/university.db"


def create_database():
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cfu INTEGER NOT NULL,
            year INTEGER NOT NULL,
            track TEXT NOT NULL
        )
    """)

    cursor.executemany("""
        INSERT INTO courses (name, cfu, year, track)
        VALUES (?, ?, ?, ?)
    """, COURSES)

    connection.commit()
    connection.close()

    print("Database created successfully.")


if __name__ == "__main__":
    create_database()
