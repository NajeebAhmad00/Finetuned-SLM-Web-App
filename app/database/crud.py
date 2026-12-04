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

def create_conversation(user_id: int, title: str):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO conversations (user_id, title)
                VALUES (%s, %s)
                RETURNING id, user_id, title, created_at, updated_at;
                """,
                (user_id, title)
            )
            conversation = cursor.fetchone()
            connection.commit()
            return conversation
    finally:
        connection.close()

def get_conversation_by_user(user_id: int):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, user_id, title, created_at, updated_at
                FROM conversations
                WHERE user_id = %s
                ORDER BY updated_at DESC;
                """,
                (user_id,)
            )
            return cursor.fetchall()
    finally:
        connection.close()

def add_message(conversation_id: int, role: str, content: str):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO messages (conversation_id, role, content)
                VALUES (%s, %s, %s)
                RETURNING id, conversation_id, role, content, created_at;
                """,
                (conversation_id, role, content)
            )
            message = cursor.fetchone()
            cursor.execute(
                """
                UPDATE conversations
                SET updated_at = CURRENT_TIMESTAMP
                WHERE id = %s;
                """,
                (conversation_id,)
            )
            connection.commit()
            return message
    finally:
        connection.close()

def get_messages_by_conversation(conversation_id: int):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, conversation_id, role, content, created_at
                FROM messages
                WHERE conversation_id = %s
                ORDER BY created_at ASC;
                """,
                (conversation_id,)
            )
            return cursor.fetchall()
    finally:
        connection.close()

def get_recent_messages(conversation_id: int, limit: int = 20):
    """Fetch the latest messages, returned in chronological order for the model."""
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, conversation_id, role, content, created_at
                FROM messages
                WHERE conversation_id = %s
                ORDER BY created_at DESC, id DESC
                LIMIT %s;
                """,
                (conversation_id, limit)
            )
            return list(reversed(cursor.fetchall()))
    finally:
        connection.close()


def delete_conversation(conversation_id: int):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM conversations
                WHERE id = %s;
                """,
                (conversation_id,)
            )
            connection.commit()
    finally:
        connection.close()
