import sqlite3


DATABASE_PATH = "database/university.db"


def search_courses(search_term):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT
            c.id,
            c.number,
            c.code,
            c.name,
            c.cfu,
            c.year,
            c.semester,
            c.ssd,
            c.language
        FROM courses c
        WHERE c.name LIKE ?
        ORDER BY c.year, c.semester, c.name
    """, (f"%{search_term}%",))

    courses = cursor.fetchall()

    connection.close()

    return courses

def get_courses_by_year(year):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.id,
            c.name,
            c.cfu,
            c.year,
            c.semester,
            t.name
        FROM courses c
        LEFT JOIN course_tracks ct
            ON c.id = ct.course_id
        LEFT JOIN tracks t
            ON ct.track_id = t.id
        WHERE c.year = ?
          AND c.type IN ('mandatory', 'final')
        ORDER BY
            c.year,
            CASE
                WHEN t.name = 'comune' THEN 1
                WHEN t.name = 'automatica' THEN 2
                WHEN t.name = 'informatica' THEN 3
                ELSE 4
            END,
            c.semester,
            c.name
    """, (year,))

    courses = cursor.fetchall()

    connection.close()

    return courses

def search_professor(search_term):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT
            c.id,
            c.code,
            c.name,
            c.cfu,
            c.year,
            c.semester,
            c.ssd,
            c.language,
            ei.exam_format,
            ei.written_exam,
            ei.oral_exam,
            ei.project,
            ei.exemptions,
            ei.mandatory_attendance,
            ei.notes,
            ei.last_updated
        FROM courses c
        JOIN course_professors cp
            ON c.id = cp.course_id
        JOIN professors p
            ON cp.professor_id = p.id
        LEFT JOIN exam_info ei
            ON c.id = ei.course_id
        WHERE p.name LIKE ?
        ORDER BY c.year, c.semester, c.name
    """, (f"%{search_term}%",))

    courses = cursor.fetchall()

    connection.close()

    return courses

def get_professors(course_id):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT p.name
        FROM professors p
        JOIN course_professors cp
            ON p.id = cp.professor_id
        WHERE cp.course_id = ?
        ORDER BY p.name
    """, (course_id,))

    professors = [row[0] for row in cursor.fetchall()]

    connection.close()

    return professors

def get_tracks(course_id):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT t.name
        FROM tracks t
        JOIN course_tracks ct
            ON t.id = ct.track_id
        WHERE ct.course_id = ?
        ORDER BY t.name
    """, (course_id,))

    tracks = [row[0] for row in cursor.fetchall()]

    connection.close()

    return tracks

def get_exam_info(course_id):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            exam_format,
            written_exam,
            oral_exam,
            project,
            exemptions,
            mandatory_attendance,
            notes,
            last_updated
        FROM exam_info
        WHERE course_id = ?
    """, (course_id,))

    exam_info = cursor.fetchone()

    connection.close()

    return exam_info

def display_courses(courses):
    if not courses:
        print("Nessun insegnamento trovato.")
        return

    for course in courses:
        (
            course_id,
            number,
            code,
            name,
            cfu,
            year,
            semester,
            ssd,
            language
        ) = course

        professors = get_professors(course_id)
        tracks = get_tracks(course_id)
        exam_info = get_exam_info(course_id)

        print()
        print(f"{name}")
        print(f"Numero: {number}")
        print(f"Codice: {code}")
        print(
            f"{cfu} CFU | "
            f"{year}° anno | "
            f"{semester}° semestre"
        )

        print(f"SSD: {ssd or 'N/D'} | Lingua: {language}")

        if tracks:
            print(f"Percorso: {', '.join(tracks)}")

        if professors:
            print(f"Docenti: {', '.join(professors)}")
        else:
            print("Docenti: nessun docente inserito")

        if exam_info:
            (
                exam_format,
                written_exam,
                oral_exam,
                project,
                exemptions,
                mandatory_attendance,
                notes,
                last_updated
            ) = exam_info

            print("\nModalità d'esame:")

            if exam_format:
                print(f"Formato: {exam_format}")

            print(f"Scritto: {'Sì' if written_exam else 'No'}")
            print(f"Orale: {'Sì' if oral_exam else 'No'}")
            print(f"Progetto: {'Sì' if project else 'No'}")
            print(f"Esoneri: {'Sì' if exemptions else 'No'}")
            print(
                f"Frequenza obbligatoria: "
                f"{'Sì' if mandatory_attendance else 'No'}"
            )

            if notes:
                print(f"Note: {notes}")

            if last_updated:
                print(f"Ultimo aggiornamento: {last_updated}")
        else:
            print("\nModalità d'esame: informazioni non disponibili")

def display_optional_courses(courses, title):
    if not courses:
        print("Nessun insegnamento trovato.")
        return

    current_track = None

    print(f"\n=== {title} ===")

    for course_id, number, name, year, semester, track in courses:

        if track != current_track:
            current_track = track

            if track:
                print(f"\n--- {track.upper()} ---")

        print(
            f"- {number} | {name} | "
            f"{year}° anno | "
            f"{semester}° semestre"
        )

def get_all_courses():
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.id,
            c.number,
            c.name,
            c.year,
            c.semester,
            t.name
        FROM courses c
        LEFT JOIN course_tracks ct
            ON c.id = ct.course_id
        LEFT JOIN tracks t
            ON ct.track_id = t.id
        WHERE c.type IN ('mandatory', 'final')
        ORDER BY
            c.year,
            CASE
                WHEN c.year < 3 THEN 1
                WHEN t.name = 'informatica' THEN 2
                WHEN t.name = 'automatica' THEN 3
                ELSE 4
            END,
            c.semester,
            c.number
    """)

    courses = cursor.fetchall()

    connection.close()

    return courses

def get_elective_courses():
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.id,
            c.number,
            c.name,
            c.year,
            c.semester,
            t.name
        FROM courses c
        LEFT JOIN course_tracks ct
            ON c.id = ct.course_id
        LEFT JOIN tracks t
            ON ct.track_id = t.id
        WHERE c.type = 'elective'
        ORDER BY
            c.number
    """)

    courses = cursor.fetchall()

    connection.close()

    return courses

def get_laboratory_courses():
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.id,
            c.number,
            c.name,
            c.year,
            c.semester,
            t.name
        FROM courses c
        LEFT JOIN course_tracks ct
            ON c.id = ct.course_id
        LEFT JOIN tracks t
            ON ct.track_id = t.id
        WHERE c.type = 'laboratory'
        ORDER BY
            t.name,
            c.number
    """)

    courses = cursor.fetchall()

    connection.close()

    return courses

def display_all_courses(courses):
    if not courses:
        print("Nessun insegnamento trovato.")
        return

    print("\n=== ELENCO INSEGNAMENTI ===")

    # Primo e secondo anno
    for year in [1, 2]:

        year_courses = [
            course for course in courses
            if course[3] == year
        ]

        if not year_courses:
            continue

        print(f"\n--- {year}° ANNO ---")

        current_semester = None

        for course_id, number, name, course_year, semester, track in year_courses:

            if semester != current_semester:
                current_semester = semester
                print(f"\n{semester}° semestre")

            print(f"- {number} | {name.upper()}")

    # Terzo anno
    print("\n--- 3° ANNO ---")

    for track_name in ["informatica", "automatica"]:

        track_courses = [
            course for course in courses
            if course[3] == 3 and course[5] == track_name
        ]

        if not track_courses:
            continue

        print(f"\n### {track_name.upper()} ###")

        current_semester = None

        for course_id, number, name, year, semester, track in track_courses:

            if semester != current_semester:
                current_semester = semester
                print(f"\n{semester}° semestre")

            print(f"- {number} | {name.upper()}")

def display_courses_by_year(courses, year):
    if not courses:
        print("Nessun insegnamento trovato.")
        return

    print(f"\n=== CORSI DEL {year}° ANNO ===")

    current_track = None
    current_semester = None

    for course_id, name, cfu, course_year, semester, track in courses:

        if track != current_track:
            current_track = track
            current_semester = None

            if track == "comune":
                print("\n### COMUNE ###")
            else:
                print(f"\n### {track.upper()} ###")

        if semester != current_semester:
            current_semester = semester
            print(f"\n{semester}° semestre")

        print(f"- {name} | {cfu} CFU")

def search_course_by_number(number):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT
            c.id,
            c.number,
            c.code,
            c.name,
            c.cfu,
            c.year,
            c.semester,
            c.ssd,
            c.language
        FROM courses c
        WHERE c.number = ?
    """, (number,))

    courses = cursor.fetchall()

    connection.close()

    return courses

def main():
    while True:
        print("\n=== UNIVERSITY INFO ===")
        print("1. Elenca insegnamenti")
        print("2. Esami a scelta")
        print("3. Laboratori a scelta")
        print("4. Cerca insegnamento")
        print("5. Cerca per anno")
        print("6. Cerca per professore")
        print("7. Esci")

        choice = input("Scelta: ")

        if choice == "1":
            courses = get_all_courses()
            display_all_courses(courses)

        elif choice == "2":
            courses = get_elective_courses()
            display_optional_courses(courses, "ESAMI A SCELTA")

        elif choice == "3":
            courses = get_laboratory_courses()
            display_optional_courses(courses, "LABORATORI A SCELTA")

        elif choice == "4":
            search_term = input("Cerca insegnamento o numero: ").strip()

            if search_term.isdigit():
                courses = search_course_by_number(int(search_term))
            else:
                courses = search_courses(search_term)

            display_courses(courses)

        elif choice == "5":
            try:
                year = int(input("Anno da cercare: "))

                if year not in [1, 2, 3]:
                    print("Inserisci un anno compreso tra 1 e 3.")
                    continue

                courses = get_courses_by_year(year)
                display_courses_by_year(courses, year)

            except ValueError:
                print("Inserisci un numero valido.")

        elif choice == "6":
            search_term = input("Cerca professore: ")

            courses = search_professor(search_term)
            display_courses(courses)

        elif choice == "7":
            print("Arrivederci!")
            break

        else:
            print("Scelta non valida.")


if __name__ == "__main__":
    main()