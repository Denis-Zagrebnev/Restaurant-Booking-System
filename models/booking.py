class Booking:
    """
    Модель бронирования.
    """

    table_name = "bookings"

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS bookings (
        id SERIAL PRIMARY KEY,
        user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        table_id INT NOT NULL REFERENCES tables(id) ON DELETE CASCADE,
        start_time TIMESTAMP NOT NULL,
        end_time TIMESTAMP NOT NULL,
        description TEXT
    );
    """