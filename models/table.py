class Table:
    """
    Модель столика.
    """

    table_name = "tables"

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS tables (
        id SERIAL PRIMARY KEY,
        number INT NOT NULL UNIQUE,
        seats INT NOT NULL,
        description TEXT
    );
    """