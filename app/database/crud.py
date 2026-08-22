from app.database.connection import get_connection

def create_user(username: str, email: str, password_hash: str):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (%s, %s, %s)
                RETURNING id, username, email, created_at;
                """,
                (username, email, password_hash)
            )

            user = cursor.fetchone()
            connection.commit()

            return user
    finally:
        connection.close()

def get_user_by_email(email: str):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, username, email, password_hash, created_at
                FROM users
                WHERE email = %s;
                """,
                (email,)
            )

            return cursor.fetchone()
    finally:
        connection.close()