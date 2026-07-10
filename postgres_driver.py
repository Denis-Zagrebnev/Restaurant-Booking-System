import os
import psycopg2
from dotenv import load_dotenv


load_dotenv()

from models.user import User
from models.table import Table
from models.booking import Booking

class PostgresDriver:
    """
    Драйвер для работы с PostgreSQL.
    Хранит подключение и методы работы с данными.
    """

    def __init__(self):
        self.conn = None

    def connect(self):
        self.conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
        )

    def close(self):
        if self.conn:
            self.conn.close()

    def create_tables(self):
        """
        Создает все таблицы, если они еще не существуют.
        """
        models = [User, Table, Booking]

        with self.conn:
            with self.conn.cursor() as cur:
                for model in models:
                    cur.execute(model.create_table_sql)

    def execute(self, query, params=None, fetchone=False, fetchall=False):
        """
        Выполняет SQL-запрос.

        :param query: SQL-запрос.
        :param params: Параметры запроса.
        :param fetchone: Вернуть одну запись.
        :param fetchall: Вернуть все записи.
        """
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute(query, params)

                if fetchone:
                    return cur.fetchone()

                if fetchall:
                    return cur.fetchall()

    def add_user(self, name, age):
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (name, age)
                    VALUES (%s, %s)
                    RETURNING id;
                    """,
                    (name, age)
                )

                user_id = cur.fetchone()[0]
                return user_id
            
    def add_order(self, user_id, amount):
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO orders (user_id, amount)
                    VALUES (%s, %s);
                    """,
                    (user_id, amount)
                )                

    def get_user_totals(self):
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT
                    u.name,
                    COALESCE(SUM(o.amount), 0) AS total_amount
                FROM users u
                LEFT JOIN orders o
                    ON u.id = o.user_id
                GROUP BY u.id, u.name
                ORDER BY total_amount DESC;
            """)

            return cur.fetchall()

    def get_orders(self):
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT
                    u.name,
                    o.amount
                FROM users u
                LEFT JOIN orders o
                    ON u.id = o.user_id
                ORDER BY u.name, o.amount;
            """)

            return cur.fetchall()