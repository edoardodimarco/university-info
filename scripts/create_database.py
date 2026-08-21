import os
import sqlite3

from data.courses import COURSES
from data.professors import PROFESSORS
from data.course_professors import COURSE_PROFESSORS
from data.course_tracks import COURSE_TRACKS
from data.exam_info import EXAM_INFO

DATABASE_PATH = "database/university.db"


def create_database():
    os.makedirs("database", exist_ok=True)

    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE tracks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            number INTEGER NOT NULL UNIQUE,
            code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            cfu INTEGER NOT NULL,
            year INTEGER NOT NULL,
            semester INTEGER NOT NULL,
            ssd TEXT,
            language TEXT NOT NULL,
            type TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE exam_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL UNIQUE,
            exam_format TEXT,
            written_exam INTEGER NOT NULL DEFAULT 0,
            oral_exam INTEGER NOT NULL DEFAULT 0,
            project INTEGER NOT NULL DEFAULT 0,
            exemptions INTEGER NOT NULL DEFAULT 0,
            mandatory_attendance INTEGER NOT NULL DEFAULT 0,
            notes TEXT,
            last_updated TEXT,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE professors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE course_tracks (
            course_id INTEGER NOT NULL,
            track_id INTEGER NOT NULL,
            PRIMARY KEY (course_id, track_id),
            FOREIGN KEY (course_id) REFERENCES courses(id),
            FOREIGN KEY (track_id) REFERENCES tracks(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE course_professors (
            course_id INTEGER NOT NULL,
            professor_id INTEGER NOT NULL,
            channel INTEGER,
            PRIMARY KEY (course_id, professor_id, channel),
            FOREIGN KEY (course_id) REFERENCES courses(id),
            FOREIGN KEY (professor_id) REFERENCES professors(id)
        )
    """)

    # Percorsi
    cursor.executemany(
        "INSERT INTO tracks (name) VALUES (?)",
        [
            ("comune",),
            ("informatica",),
            ("automatica",),
        ],
    )

    # Corsi
    cursor.executemany(
        """
        INSERT INTO courses
        (number, code, name, cfu, year, semester, ssd, language, type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                course["number"],
                course["code"],
                course["name"],
                course["cfu"],
                course["year"],
                course["semester"],
                course["ssd"],
                course["language"],
                course["type"],
            )
            for course in COURSES
        ],
    )

    # Professori
    cursor.executemany(
        "INSERT INTO professors (name) VALUES (?)",
        [(professor,) for professor in PROFESSORS],
    )

    # Associazione corsi-professori
    for course_code, professor_names in COURSE_PROFESSORS.items():

        cursor.execute(
            "SELECT id FROM courses WHERE code = ?",
            (course_code,),
        )

        course = cursor.fetchone()

        if course is None:
            print(f"Warning: course {course_code} not found.")
            continue

        course_id = course[0]

        for professor_name in professor_names:

            cursor.execute(
                "SELECT id FROM professors WHERE name = ?",
                (professor_name,),
            )

            professor = cursor.fetchone()

            if professor is None:
                print(f"Warning: professor {professor_name} not found.")
                continue

            professor_id = professor[0]

            cursor.execute(
                """
                INSERT INTO course_professors
                (course_id, professor_id, channel)
                VALUES (?, ?, ?)
                """,
                (course_id, professor_id, None),
            )

    # Associazione corsi-percorsi
    for course_code, track_names in COURSE_TRACKS.items():

        cursor.execute(
            "SELECT id FROM courses WHERE code = ?",
            (course_code,),
        )

        course = cursor.fetchone()

        if course is None:
            print(f"Warning: course {course_code} not found.")
            continue

        course_id = course[0]

        for track_name in track_names:

            cursor.execute(
                "SELECT id FROM tracks WHERE name = ?",
                (track_name,),
            )

            track = cursor.fetchone()

            if track is None:
                print(f"Warning: track {track_name} not found.")
                continue

            track_id = track[0]

            cursor.execute(
                """
                INSERT INTO course_tracks
                (course_id, track_id)
                VALUES (?, ?)
                """,
                (course_id, track_id),
            )

    # Informazioni sugli esami
    for course_code, info in EXAM_INFO.items():

        cursor.execute(
            "SELECT id FROM courses WHERE code = ?",
            (course_code,),
        )

        course = cursor.fetchone()

        if course is None:
            print(f"Warning: course {course_code} not found.")
            continue

        course_id = course[0]

        cursor.execute(
            """
            INSERT INTO exam_info (
                course_id,
                exam_format,
                written_exam,
                oral_exam,
                project,
                exemptions,
                mandatory_attendance,
                notes,
                last_updated
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                course_id,
                info.get("exam_format"),
                int(info.get("written_exam", False)),
                int(info.get("oral_exam", False)),
                int(info.get("project", False)),
                int(info.get("exemptions", False)),
                int(info.get("mandatory_attendance", False)),
                info.get("notes"),
                info.get("last_updated"),
            ),
        )

    connection.commit()
    connection.close()

    print("Database created successfully.")


if __name__ == "__main__":
    create_database()