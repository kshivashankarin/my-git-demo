import sqlite3

def execute_query(query):
    conn = sqlite3.connect("my_students.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute(query)

    results = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return results


result = execute_query("select count(1) from students")


print(result)