import mysql.connector
from config import DB_CONFIG

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def save_result(file1, file2, jaccard, lcs,
                similarity, level, user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """INSERT INTO comparisons
        (file1, file2, jaccard, lcs, similarity,
        level, user_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        (file1, file2, jaccard, lcs,
         similarity, level, user_id)
    )

    conn.commit()
    comparison_id = cursor.lastrowid

    cursor.close()
    conn.close()

    return comparison_id

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO comparisons
    (file1, file2, jaccard, lcs, similarity, level)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.execute(query, (
        file1, file2, jaccard, lcs,
        similarity, level
    ))

    conn.commit()
    comparison_id = cursor.lastrowid

    cursor.close()
    conn.close()

    return comparison_id


def get_history(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM comparisons WHERE user_id = %s ORDER BY id DESC",
        (user_id,)
    )

    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results


def get_result(comparison_id, user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """SELECT * FROM comparisons
        WHERE id = %s AND user_id = %s""",
        (comparison_id, user_id)
    )

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result

    return result
def delete_result(comparison_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """DELETE FROM comparisons
        WHERE id = %s AND user_id = %s""",
        (comparison_id, user_id)
    )

    conn.commit()
    cursor.close()
    conn.close()


def clear_history(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM comparisons WHERE user_id = %s",
        (user_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()


def create_user(username, email, password_hash):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """INSERT INTO users
            (username, email, password_hash)
            VALUES (%s, %s, %s)""",
            (username, email, password_hash)
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def get_user_by_email(email):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()