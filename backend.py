from postgres_driver import PostgresDriver


class Backend:
    """
    Бизнес-логика системы бронирования.
    """

    def __init__(self):
        self.driver = PostgresDriver()
        self.driver.connect()

    def close(self):
        self.driver.close()

    def migrate(self) -> None:
        """Добавляет столбец description, если его нет."""
        queries = [
            """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'tables' AND column_name = 'description'
                ) THEN
                    ALTER TABLE tables ADD COLUMN description TEXT;
                END IF;
            END
            $$;
            """,
            """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'bookings' AND column_name = 'description'
                ) THEN
                    ALTER TABLE bookings ADD COLUMN description TEXT;
                END IF;
            END
            $$;
            """,
        ]
        with self.driver.conn:
            with self.driver.conn.cursor() as cur:
                for q in queries:
                    cur.execute(q)

    def create_user(self, name, phone, email):
        query = """
        INSERT INTO users (name, phone, email)
        VALUES (%s, %s, %s)
        RETURNING id;
        """

        result = self.driver.execute(
            query,
            (name, phone, email),
            fetchone=True
        )

        return result[0]
    
    def create_table(self, number, seats, description=None):
        query = """
        INSERT INTO tables (number, seats, description)
        VALUES (%s, %s, %s)
        RETURNING id;
        """

        result = self.driver.execute(
            query,
            (number, seats, description),
            fetchone=True
        )

        return result[0]
    
    def create_booking(self, user_id, table_id, start_time, end_time, description=None):

        if not self.check_table_availability(
            table_id,
            start_time,
            end_time
        ):
            raise ValueError("Стол уже забронирован на это время")

        query = """
        INSERT INTO bookings 
        (user_id, table_id, start_time, end_time, description)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
        """

        result = self.driver.execute(
            query,
            (user_id, table_id, start_time, end_time, description),
            fetchone=True
        )

        return result[0]
    
    def get_all_bookings(self):
        query = """
        SELECT
            b.id,
            u.name,
            t.number,
            b.start_time,
            b.end_time,
            b.description
        FROM bookings b
        JOIN users u
            ON b.user_id = u.id
        JOIN tables t
            ON b.table_id = t.id
        ORDER BY b.start_time;
        """

        return self.driver.execute(
            query,
            fetchall=True
        )
    
    def get_users(self):
        query = """
        SELECT id, name, phone, email
        FROM users
        ORDER BY id;
        """

        return self.driver.execute(
            query,
            fetchall=True
        )
    
    def get_tables(self):
        query = """
        SELECT id, number, seats, description
        FROM tables
        ORDER BY number;
        """

        return self.driver.execute(
            query=query,
            fetchall=True
        )

    def update_user(self, user_id, name, phone, email):
        query = """
        UPDATE users
        SET name=%s, phone=%s, email=%s
        WHERE id=%s;
        """

        self.driver.execute(
            query,
            (name, phone, email, user_id)
        )

    def delete_user(self, user_id):
        query = """
        DELETE FROM users
        WHERE id=%s;
        """

        self.driver.execute(
            query,
            (user_id,)
        )

    def update_table(self, table_id, number, seats, description=None):
        query = """
        UPDATE tables
        SET number=%s, seats=%s, description=%s
        WHERE id=%s;
        """

        self.driver.execute(
            query,
            (number, seats, description, table_id)
        )

    def delete_table(self, table_id):
        query = """
        DELETE FROM tables
        WHERE id=%s;
        """

        self.driver.execute(
            query,
            (table_id,)
        )

    def update_booking(self, booking_id, user_id, table_id, start_time, end_time, description=None):
        query = """
        UPDATE bookings
        SET user_id=%s,
            table_id=%s,
            start_time=%s,
            end_time=%s,
            description=%s
        WHERE id=%s;
        """

        self.driver.execute(
            query,
            (user_id, table_id, start_time, end_time, description, booking_id)
        )

    def delete_booking(self, booking_id):
        query = """
        DELETE FROM bookings
        WHERE id=%s;
        """

        self.driver.execute(
            query,
            (booking_id,)
        )

    
    def get_booking_by_id(self, booking_id):
        """Возвращает объект бронирования по ID."""
        query = """
        SELECT id, user_id, table_id, start_time, end_time, description
        FROM bookings
        WHERE id = %s;
        """
        result = self.driver.execute(
            query,
            (booking_id,),
            fetchone=True
        )
        if result:
            return type('Booking', (), {
                'id': result[0],
                'user_id': result[1],
                'table_id': result[2],
                'start_time': result[3],
                'end_time': result[4],
                'description': result[5]
            })()
        return None

    def check_table_availability(self, table_id, start_time, end_time):
        query = """
        SELECT id
        FROM bookings
        WHERE table_id = %s
        AND start_time < %s
        AND end_time > %s;
        """

        result = self.driver.execute(
            query,
            (table_id, end_time, start_time),
            fetchone=True
        )

        return result is None
    