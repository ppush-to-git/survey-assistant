import sqlite3

DB_PATH = "database/profile.db"


def get_connection():

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn

def initialize_database():

    conn = get_connection()

    with open("database/schema.sql", "r") as file:
        schema = file.read()

    conn.executescript(schema)

    conn.commit()
    conn.close()

def add_profile_data(category, field, value, data_type="text",
                     information_type="fact"):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO profile
            (category, field, value, data_type, information_type)
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(category, field)
            DO UPDATE SET
                value = excluded.value,
                data_type = excluded.data_type,
                information_type = excluded.information_type,
                updated_at = CURRENT_TIMESTAMP
            """,
            (category, field, str(value), data_type, information_type)
        )

        conn.commit()

    finally:
        conn.close()

def get_profile_data(category, field):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT value FROM profile
        WHERE category = ? AND field = ?
        """,
        (category, field)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else None

def update_profile_data(category, field, value):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE profile
        SET value = ?, updated_at = CURRENT_TIMESTAMP
        WHERE category = ? AND field = ?
        """,
        (str(value), category, field)
    )

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated

def get_all_profile_data():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM profile ORDER BY category, field"
    )

    results = cursor.fetchall()
    conn.close()

    return results  

def delete_profile_data(category, field):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE FROM profile
            WHERE category = ? AND field = ?
            """,
            (category, field)
        )

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()

def get_category_data(category):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT field, value, data_type, information_type
            FROM profile
            WHERE category = ?
            ORDER BY field
            """,
            (category,)
        )

        return cursor.fetchall()

    finally:
        conn.close()


def add_question_alias(question_alias, category, field):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO question_aliases (question_alias, category, field)
            VALUES (?, ?, ?)
        """, (question_alias, category, field))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_question_alias(question_alias):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT question_alias, category, field
            FROM question_aliases
            WHERE question_alias = ?
        """, (question_alias,))

        return cursor.fetchone()

    finally:
        conn.close()


def get_all_question_aliases():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT question_alias, category, field
            FROM question_aliases
            ORDER BY id
        """)

        return cursor.fetchall()

    finally:
        conn.close()


def delete_question_alias(question_alias):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM question_aliases
            WHERE question_alias = ?
        """, (question_alias,))

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()
