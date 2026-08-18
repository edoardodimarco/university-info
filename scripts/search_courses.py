import sqlite3


DATABASE_PATH = "database/university.db"


def search_courses(search_term):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, cfu, year, semester, track
        FROM courses
        WHERE name LIKE ?
        ORDER BY year, semester, name
    """, (f"%{search_term}%",))

    courses = cursor.fetchall()

    connection.close()

    return courses


def get_courses_by_year(year):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, cfu, year, semester, track
        FROM courses
        WHERE year = ?
        ORDER BY semester, name
    """, (year,))

    courses = cursor.fetchall()

    connection.close()

    return courses


def display_courses(courses):
    if not courses:
        print("Nessun insegnamento trovato.")
        return

    for course in courses:
        name, cfu, year, semester, track = course

        print(
            f"{name} | {cfu} CFU | "
            f"{year}° anno | {semester}° semestre | {track}"
        )


def main():
    while True:
        print("\n=== UNIVERSITY INFO ===")
        print("1. Cerca insegnamento")
        print("2. Cerca per anno")
        print("3. Esci")

        choice = input("Scelta: ")

        if choice == "1":
            search_term = input("Cerca insegnamento: ")

            courses = search_courses(search_term)
            display_courses(courses)

        elif choice == "2":
            year = int(input("Anno da cercare: "))

            courses = get_courses_by_year(year)
            display_courses(courses)

        elif choice == "3":
            print("Arrivederci!")
            break

        else:
            print("Scelta non valida.")


if __name__ == "__main__":
    main()