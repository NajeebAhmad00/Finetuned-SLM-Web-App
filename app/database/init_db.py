"""Create missing app tables in the database selected by get_connection()."""

from pathlib import Path

from app.database.connection import get_connection


def main():
    schema = Path(__file__).with_name('schema.sql').read_text(encoding='utf-8')
    with get_connection() as connection:
        connection.execute(schema, prepare=False)
    print('Database tables initialized successfully.')


if __name__ == '__main__':
    main()
