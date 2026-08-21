import sqlite3


DATABASE_PATH = "database/university.db"


connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT
        courses.name,
        exam_info.exam_format,
        exam_info.written_exam,
        exam_info.oral_exam,
        exam_info.project,
        exam_info.exemptions,
        exam_info.mandatory_attendance,
        exam_info.notes,
        exam_info.last_updated
    FROM exam_info
    JOIN courses ON courses.id = exam_info.course_id
    ORDER BY courses.year, courses.semester, courses.name
""")

results = cursor.fetchall()

connection.close()


for result in results:
    print(result)