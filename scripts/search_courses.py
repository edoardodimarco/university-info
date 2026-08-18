import sqlite3


DATABASE_PATH = "database/university.db"


def search_courses(search_term):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, cfu, year, track
        FROM courses
        WHERE name LIKE ?
        ORDER BY year, name
    """, (f"%{search_term}%",))

    courses = cursor.fetchall()

    connection.close()

    return courses


def main():
    search_term = input("Cerca insegnamento: ")

    courses = search_courses(search_term)

    if not courses:
        print("Nessun insegnamento trovato.")
        return

    for course in courses:
        name, cfu, year, track = course

        print(
            f"{name} | {cfu} CFU | "
            f"{year}° anno | {track}"
        )


if __name__ == "__main__":
    main()