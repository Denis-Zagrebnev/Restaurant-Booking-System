"""
Графический интерфейс системы бронирования столиков.
Запуск: python app.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


# =============================================================================
# Импорт backend и моделей
# =============================================================================
from backend import Backend
from models.user import User
from models.table import Table
from models.booking import Booking


# =============================================================================
# Вспомогательная функция: аккуратный вывод в консоль
# =============================================================================
def log(message: str) -> None:
    """Выводит сообщение в консоль с меткой времени."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")


# =============================================================================
# Функции вывода данных в консоль
# =============================================================================
def print_bookings(bookings: list) -> None:
    """Выводит таблицу всех бронирований в консоль."""
    if not bookings:
        log("Бронирования отсутствуют.")
        return

    print("\n" + "=" * 100)
    print("  ВСЕ БРОНИРОВАНИЯ")
    print("-" * 100)
    print(f"  {'ID':>4} | {'Пользователь':<20} | {'Столик':>8} | {'Начало':<19} | {'Конец':<19} | {'Описание':<15}")
    print("-" * 100)
    for row in bookings:
        bid, name, number, start, end, desc = row
        start_str = str(start)[:19]
        end_str = str(end)[:19]
        desc_str = str(desc) if desc else "—"
        print(f"  {bid:>4} | {name:<20} | {number:>8} | {start_str:<19} | {end_str:<19} | {desc_str:<15}")
    print("=" * 100 + "\n")


def print_users(users: list) -> None:
    """Выводит таблицу всех пользователей в консоль."""
    if not users:
        log("Пользователи отсутствуют.")
        return

    print("\n" + "=" * 65)
    print("  ВСЕ ПОЛЬЗОВАТЕЛИ")
    print("-" * 65)
    print(f"  {'ID':>4} | {'Имя':<20} | {'Телефон':<15} | {'Email':<20}")
    print("-" * 65)
    for row in users:
        uid, name, phone, email = row
        print(f"  {uid:>4} | {name:<20} | {phone:<15} | {email:<20}")
    print("=" * 65 + "\n")


def print_tables(tables: list) -> None:
    """Выводит таблицу всех столиков в консоль."""
    if not tables:
        log("Столики отсутствуют.")
        return

    print("\n" + "=" * 65)
    print("  ВСЕ СТОЛИКИ")
    print("-" * 65)
    print(f"  {'ID':>4} | {'№':>4} | {'Мест':>6} | {'Описание':<25}")
    print("-" * 65)
    for row in tables:
        tid, number, seats, desc = row
        desc_str = str(desc) if desc else "—"
        print(f"  {tid:>4} | {number:>4} | {seats:>6} | {desc_str:<25}")
    print("=" * 65 + "\n")


# =============================================================================
# Класс графического интерфейса
# =============================================================================
class BookingApp:
    """Основное приложение с вкладками для управления бронированием."""

    def __init__(self, backend: Backend):
        self.backend = backend
        self.root = tk.Tk()
        self.root.title("Система бронирования столиков")
        self.root.geometry("1000x650")
        self._table_map = {}  # {номер: id}

        self._build_ui()
        log("Графический интерфейс запущен.")

    # ------------------------------------------------------------------
    # Построение интерфейса
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """Создаёт вкладки и все элементы интерфейса."""
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- Вкладка 1: Пользователи ---
        tab_users = ttk.Frame(notebook)
        notebook.add(tab_users, text="  Пользователи  ")
        self._build_users_tab(tab_users)

        # --- Вкладка 2: Столики ---
        tab_tables = ttk.Frame(notebook)
        notebook.add(tab_tables, text="  Столики  ")
        self._build_tables_tab(tab_tables)

        # --- Вкладка 3: Бронирования ---
        tab_bookings = ttk.Frame(notebook)
        notebook.add(tab_bookings, text="  Бронирования  ")
        self._build_bookings_tab(tab_bookings)

        # Кнопка обновления данных (глобальная)
        btn_refresh = tk.Button(
            self.root,
            text="Обновить все данные",
            command=self._refresh_all,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
        )
        btn_refresh.pack(pady=(0, 5))

    # ------------------------------------------------------------------
    # Вкладка: Пользователи
    # ------------------------------------------------------------------
    def _build_users_tab(self, parent: tk.Frame) -> None:
        """Интерфейс вкладки управления пользователями."""
        # --- Форма добавления/редактирования ---
        form = ttk.LabelFrame(parent, text="Добавить/редактировать пользователя", padding=10)
        form.pack(fill=tk.X, padx=5, pady=(5, 0))

        ttk.Label(form, text="Имя:").grid(row=0, column=0, sticky=tk.W)
        self.user_name = ttk.Entry(form, width=30)
        self.user_name.grid(row=0, column=1, padx=5)

        ttk.Label(form, text="Телефон:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.user_phone = ttk.Entry(form, width=20)
        self.user_phone.grid(row=0, column=3, padx=5)

        ttk.Label(form, text="Email:").grid(row=0, column=4, sticky=tk.W, padx=(20, 0))
        self.user_email = ttk.Entry(form, width=25)
        self.user_email.grid(row=0, column=5, padx=5)

        # --- Таблица пользователей ---
        table_frame = ttk.LabelFrame(parent, text="Список пользователей", padding=5)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "name", "phone", "email")
        self.tree_users = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=12
        )
        self.tree_users.heading("id", text="ID")
        self.tree_users.heading("name", text="Имя")
        self.tree_users.heading("phone", text="Телефон")
        self.tree_users.heading("email", text="Email")
        self.tree_users.column("id", width=50)
        self.tree_users.column("name", width=200)
        self.tree_users.column("phone", width=150)
        self.tree_users.column("email", width=250)

        scrollbar = ttk.Scrollbar(
            table_frame, orient=tk.VERTICAL, command=self.tree_users.yview
        )
        self.tree_users.configure(yscroll=scrollbar.set)
        self.tree_users.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Обработчик клика по строке
        self.tree_users.bind("<<TreeviewSelect>>", self._on_user_select)

        # --- Кнопки действий ---
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(form, text="Добавить", command=self._add_user).grid(
            row=0, column=6, padx=(10, 0)
        )
        ttk.Button(
            btn_frame, text="Обновить список", command=self._refresh_users
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            btn_frame, text="Обновить", command=self._update_user
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            btn_frame, text="Удалить", command=self._delete_user
        ).pack(side=tk.LEFT, padx=2)

        # Загрузка данных
        self._refresh_users()

    # ------------------------------------------------------------------
    # Вкладка: Столики
    # ------------------------------------------------------------------
    def _build_tables_tab(self, parent: tk.Frame) -> None:
        """Интерфейс вкладки управления столиками."""
        # --- Форма добавления/редактирования ---
        form = ttk.LabelFrame(parent, text="Добавить/редактировать столик", padding=10)
        form.pack(fill=tk.X, padx=5, pady=(5, 0))

        ttk.Label(form, text="№ столика:").grid(row=0, column=0, sticky=tk.W)
        self.table_number = ttk.Entry(form, width=10)
        self.table_number.grid(row=0, column=1, padx=5)

        ttk.Label(form, text="Мест:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.table_seats = ttk.Entry(form, width=10)
        self.table_seats.grid(row=0, column=3, padx=5)

        ttk.Label(form, text="Описание:").grid(row=0, column=4, sticky=tk.W, padx=(20, 0))
        self.table_description = ttk.Entry(form, width=25)
        self.table_description.grid(row=0, column=5, padx=5)

        # --- Таблица столиков ---
        table_frame = ttk.LabelFrame(parent, text="Список столиков", padding=5)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "number", "seats", "description")
        self.tree_tables = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=12
        )
        self.tree_tables.heading("id", text="ID")
        self.tree_tables.heading("number", text="№")
        self.tree_tables.heading("seats", text="Мест")
        self.tree_tables.heading("description", text="Описание")
        self.tree_tables.column("id", width=50)
        self.tree_tables.column("number", width=70)
        self.tree_tables.column("seats", width=70)
        self.tree_tables.column("description", width=300)

        scrollbar = ttk.Scrollbar(
            table_frame, orient=tk.VERTICAL, command=self.tree_tables.yview
        )
        self.tree_tables.configure(yscroll=scrollbar.set)
        self.tree_tables.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Обработчик клика по строке
        self.tree_tables.bind("<<TreeviewSelect>>", self._on_table_select)

        # --- Кнопки действий ---
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(form, text="Добавить", command=self._add_table).grid(
            row=0, column=6, padx=(10, 0)
        )
        ttk.Button(
            btn_frame, text="Обновить список", command=self._refresh_tables
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            btn_frame, text="Обновить", command=self._update_table
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            btn_frame, text="Удалить", command=self._delete_table
        ).pack(side=tk.LEFT, padx=2)

        # Загрузка данных
        self._refresh_tables()

    # ------------------------------------------------------------------
    # Вкладка: Бронирования
    # ------------------------------------------------------------------
    def _build_bookings_tab(self, parent: tk.Frame) -> None:
        """Интерфейс вкладки управления бронированиями."""
        # --- Форма добавления/редактирования ---
        form = ttk.LabelFrame(parent, text="Создать/редактировать бронирование", padding=10)
        form.pack(fill=tk.X, padx=5, pady=(5, 0))

        # Строка 0: пользователь и столик (выпадающие списки)
        ttk.Label(form, text="Пользователь:").grid(row=0, column=0, sticky=tk.W)
        self.booking_user_combo = ttk.Combobox(form, width=18, state="readonly")
        self.booking_user_combo.grid(row=0, column=1, padx=5)

        ttk.Label(form, text="Столик:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.booking_table_combo = ttk.Combobox(form, width=18, state="readonly")
        self.booking_table_combo.grid(row=0, column=3, padx=5)

        # Строка 1: Дата начала + Время с (в одной строке)
        ttk.Label(form, text="Дата начала:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        ttk.Label(form, text="ДД:").grid(row=1, column=1, sticky=tk.E, pady=(10, 0))
        self.booking_start_day = ttk.Entry(form, width=4)
        self.booking_start_day.grid(row=1, column=1, padx=25, pady=(10, 0))
        ttk.Label(form, text="ММ:").grid(row=1, column=2, sticky=tk.E, pady=(10, 0))
        self.booking_start_month = ttk.Entry(form, width=4)
        self.booking_start_month.grid(row=1, column=2, padx=25, pady=(10, 0))
        ttk.Label(form, text="ГГГГ:").grid(row=1, column=3, sticky=tk.E, pady=(10, 0))
        self.booking_start_year = ttk.Entry(form, width=6)
        self.booking_start_year.grid(row=1, column=3, padx=40, pady=(10, 0))

        # Отступ
        ttk.Label(form, text="").grid(row=1, column=4, padx=15, pady=(10, 0))

        ttk.Label(form, text="Время с:").grid(row=1, column=5, sticky=tk.W, pady=(10, 0))
        ttk.Label(form, text="ЧЧ:").grid(row=1, column=6, sticky=tk.E, pady=(10, 0))
        self.booking_start_hour = ttk.Entry(form, width=4)
        self.booking_start_hour.grid(row=1, column=6, padx=25, pady=(10, 0))
        ttk.Label(form, text="ММ:").grid(row=1, column=7, sticky=tk.E, pady=(10, 0))
        self.booking_start_minute = ttk.Entry(form, width=4)
        self.booking_start_minute.grid(row=1, column=7, padx=25, pady=(10, 0))

        # Строка 2: Дата конца + Время по (в одной строке)
        ttk.Label(form, text="Дата конца:").grid(row=2, column=0, sticky=tk.W, pady=(5, 0))
        ttk.Label(form, text="ДД:").grid(row=2, column=1, sticky=tk.E, pady=(5, 0))
        self.booking_end_day = ttk.Entry(form, width=4)
        self.booking_end_day.grid(row=2, column=1, padx=25, pady=(5, 0))
        ttk.Label(form, text="ММ:").grid(row=2, column=2, sticky=tk.E, pady=(5, 0))
        self.booking_end_month = ttk.Entry(form, width=4)
        self.booking_end_month.grid(row=2, column=2, padx=25, pady=(5, 0))
        ttk.Label(form, text="ГГГГ:").grid(row=2, column=3, sticky=tk.E, pady=(5, 0))
        self.booking_end_year = ttk.Entry(form, width=6)
        self.booking_end_year.grid(row=2, column=3, padx=40, pady=(5, 0))

        # Отступ
        ttk.Label(form, text="").grid(row=2, column=4, padx=15, pady=(5, 0))

        ttk.Label(form, text="Время по:").grid(row=2, column=5, sticky=tk.W, pady=(5, 0))
        ttk.Label(form, text="ЧЧ:").grid(row=2, column=6, sticky=tk.E, pady=(5, 0))
        self.booking_end_hour = ttk.Entry(form, width=4)
        self.booking_end_hour.grid(row=2, column=6, padx=25, pady=(5, 0))
        ttk.Label(form, text="ММ:").grid(row=2, column=7, sticky=tk.E, pady=(5, 0))
        self.booking_end_minute = ttk.Entry(form, width=4)
        self.booking_end_minute.grid(row=2, column=7, padx=25, pady=(5, 0))

        # Строка 3: описание
        ttk.Label(form, text="Описание:").grid(row=3, column=0, sticky=tk.W, pady=(5, 0))
        self.booking_description_combo = ttk.Combobox(
            form, values=["Нет описания"], width=18, state="readonly"
        )
        self.booking_description_combo.grid(row=3, column=1, padx=5, pady=(5, 0))

        # --- Таблица бронирований ---
        table_frame = ttk.LabelFrame(parent, text="Список бронирований", padding=5)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "user", "table", "start", "end", "description")
        self.tree_bookings = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=12
        )
        self.tree_bookings.heading("id", text="ID")
        self.tree_bookings.heading("user", text="Пользователь")
        self.tree_bookings.heading("table", text="Столик")
        self.tree_bookings.heading("start", text="Начало")
        self.tree_bookings.heading("end", text="Конец")
        self.tree_bookings.heading("description", text="Описание")
        self.tree_bookings.column("id", width=45)
        self.tree_bookings.column("user", width=170)
        self.tree_bookings.column("table", width=60)
        self.tree_bookings.column("start", width=155)
        self.tree_bookings.column("end", width=155)
        self.tree_bookings.column("description", width=130)

        scrollbar = ttk.Scrollbar(
            table_frame, orient=tk.VERTICAL, command=self.tree_bookings.yview
        )
        self.tree_bookings.configure(yscroll=scrollbar.set)
        self.tree_bookings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Обработчик клика по строке
        self.tree_bookings.bind("<<TreeviewSelect>>", self._on_booking_select)

        # --- Кнопки действий ---
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(form, text="Создать", command=self._add_booking).grid(
            row=0, column=4, rowspan=4, padx=(40, 0), pady=5
        )
        ttk.Button(
            btn_frame, text="Обновить список", command=self._refresh_bookings
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            btn_frame, text="Обновить", command=self._update_booking
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            btn_frame, text="Удалить", command=self._delete_booking
        ).pack(side=tk.LEFT, padx=2)

        # Загрузка данных
        self._refresh_bookings()

    # ------------------------------------------------------------------
    # Вспомогательные методы: заполнение выпадающих списков
    # ------------------------------------------------------------------
    def _populate_user_combo(self) -> None:
        """Заполняет выпадающий список пользователей."""
        users = self.backend.get_users()
        self.booking_user_combo["values"] = [f"{u[0]} - {u[1]}" for u in users]
        if self.booking_user_combo["values"]:
            self.booking_user_combo.current(0)

    def _populate_table_combo(self) -> None:
        """Заполняет выпадающий список столиков по номерам."""
        tables = self.backend.get_tables()
        self._table_map = {}  # {номер: id}
        for t in tables:
            self._table_map[t[1]] = t[0]
            log(f"DEBUG table_map: number={t[1]} (type={type(t[1]).__name__}), id={t[0]}")
        self.booking_table_combo["values"] = [str(t[1]) for t in tables]
        if self.booking_table_combo["values"]:
            self.booking_table_combo.current(0)
        log(f"UI: обновлён список столиков в комбо ({len(tables)} записей)")

    def _populate_description_combo(self) -> None:
        """Заполняет выпадающий список описаний из уникальных описаний столиков."""
        tables = self.backend.get_tables()
        descriptions = set()
        for t in tables:
            desc = t[3] if len(t) > 3 and t[3] else None
            if desc:
                descriptions.add(desc)
        values = list(descriptions) + ["Нет описания"]
        self.booking_description_combo["values"] = values
        if values:
            self.booking_description_combo.current(len(values) - 1)

    def _parse_user_combo(self, combo_value: str) -> int:
        """Извлекает ID пользователя из строки вида 'ID - Имя'."""
        user_id = int(combo_value.split(" - ")[0])
        return user_id

    def _parse_table_combo(self, combo_value: str) -> int:
        """Извлекает ID столика из строки вида 'номер'."""
        try:
            table_num = int(combo_value)
            table_id = self._table_map.get(table_num)
            log(f"DEBUG parse_table: combo_value={combo_value}, table_num={table_num}, table_map={self._table_map}, result={table_id}")
            if table_id is None:
                raise ValueError(f"Столик с номером {combo_value} не найден")
            return table_id
        except (ValueError, TypeError) as e:
            log(f"DEBUG parse_table ERROR: combo_value={combo_value}, table_map={self._table_map}, error={e}")
            raise

    # ------------------------------------------------------------------
    # Обработчики выбора строк в таблицах
    # ------------------------------------------------------------------
    # Обработчики выбора строк в таблицах
    # ------------------------------------------------------------------
    def _on_user_select(self, event) -> None:
        """При клике на строку заполняет поля формы данными пользователя."""
        selection = self.tree_users.selection()
        if not selection:
            return

        item = self.tree_users.item(selection[0])
        values = item["values"]
        # values = (id, name, phone, email)
        self.user_name.delete(0, tk.END)
        self.user_name.insert(0, values[1])
        self.user_phone.delete(0, tk.END)
        self.user_phone.insert(0, values[2])
        self.user_email.delete(0, tk.END)
        self.user_email.insert(0, values[3])
        log(f"UI: выбрана строка пользователя id={values[0]}")

    def _on_table_select(self, event) -> None:
        """При клике на строку заполняет поля формы данными столика."""
        selection = self.tree_tables.selection()
        if not selection:
            return

        item = self.tree_tables.item(selection[0])
        values = item["values"]
        # values = (id, number, seats, description)
        self.table_number.delete(0, tk.END)
        self.table_number.insert(0, values[1])
        self.table_seats.delete(0, tk.END)
        self.table_seats.insert(0, values[2])
        desc = values[3] if values[3] and values[3] != "—" else ""
        self.table_description.delete(0, tk.END)
        self.table_description.insert(0, desc)
        log(f"UI: выбрана строка столика id={values[0]}")

    def _on_booking_select(self, event) -> None:
        """При клике на строку заполняет поля формы данными бронирования."""
        selection = self.tree_bookings.selection()
        if not selection:
            return

        item = self.tree_bookings.item(selection[0])
        values = item["values"]
        # values = (id, user, table, start, end, description)
        booking_id = values[0]
        user_name = values[1]
        table_number = values[2]
        start_str = str(values[3])[:19]
        end_str = str(values[4])[:19]
        desc = values[5] if values[5] and values[5] != "—" else ""

        log(f"DEBUG select: booking_id={booking_id}, table_number={table_number} (type={type(table_number).__name__}), table_map keys={list(self._table_map.keys())}")

        # Получаем ID пользователя из выпадающего списка
        users = self.backend.get_users()
        user_id = None
        for u in users:
            if u[1] == user_name:
                user_id = u[0]
                break
        if user_id is not None:
            user_combo_value = f"{user_id} - {user_name}"
            self.booking_user_combo.set(user_combo_value)

        # Получаем ID столика из выпадающего списка
        tables = self.backend.get_tables()
        table_id = None
        for t in tables:
            if str(t[1]) == str(table_number):
                table_id = t[0]
                break
        if table_id is not None:
            self.booking_table_combo.set(str(table_number))
            log(f"DEBUG select: set table_combo to {table_number}, found table_id={table_id}")
        else:
            log(f"DEBUG select: WARNING - table_id not found for table_number={table_number}")

        # Заполняем дату и время начала
        try:
            start_dt = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
            self.booking_start_day.delete(0, tk.END)
            self.booking_start_day.insert(0, start_dt.day)
            self.booking_start_month.delete(0, tk.END)
            self.booking_start_month.insert(0, start_dt.month)
            self.booking_start_year.delete(0, tk.END)
            self.booking_start_year.insert(0, start_dt.year)
            self.booking_start_hour.delete(0, tk.END)
            self.booking_start_hour.insert(0, start_dt.hour)
            self.booking_start_minute.delete(0, tk.END)
            self.booking_start_minute.insert(0, start_dt.minute)
        except (ValueError, TypeError):
            pass

        # Заполняем дату и время конца
        try:
            end_dt = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
            self.booking_end_day.delete(0, tk.END)
            self.booking_end_day.insert(0, end_dt.day)
            self.booking_end_month.delete(0, tk.END)
            self.booking_end_month.insert(0, end_dt.month)
            self.booking_end_year.delete(0, tk.END)
            self.booking_end_year.insert(0, end_dt.year)
            self.booking_end_hour.delete(0, tk.END)
            self.booking_end_hour.insert(0, end_dt.hour)
            self.booking_end_minute.delete(0, tk.END)
            self.booking_end_minute.insert(0, end_dt.minute)
        except (ValueError, TypeError):
            pass

        # Заполняем описание
        self.booking_description_combo.set(desc if desc else "Нет описания")

        log(f"UI: выбрана строка бронирования id={booking_id}")

    # ------------------------------------------------------------------
    # Действия: Пользователи
    # ------------------------------------------------------------------
    def _add_user(self) -> None:
        """Добавление нового пользователя через интерфейс."""
        name = self.user_name.get().strip()
        phone = self.user_phone.get().strip()
        email = self.user_email.get().strip()

        if not name or not phone or not email:
            messagebox.showwarning("Ошибка", "Заполните все поля!")
            return

        try:
            uid = self.backend.create_user(name, phone, email)
            messagebox.showinfo("Успех", f"Пользователь создан (id={uid})")
            log(f"UI: добавлен пользователь {name} (id={uid})")
            self.user_name.delete(0, tk.END)
            self.user_phone.delete(0, tk.END)
            self.user_email.delete(0, tk.END)
            self._refresh_users()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить пользователя:\n{e}")

    def _update_user(self) -> None:
        """Обновление данных выбранного пользователя из полей формы."""
        selection = self.tree_users.selection()
        if not selection:
            messagebox.showwarning("Ошибка", "Выберите пользователя в списке!")
            return

        item = self.tree_users.item(selection[0])
        user_id = int(item["values"][0])

        name = self.user_name.get().strip()
        phone = self.user_phone.get().strip()
        email = self.user_email.get().strip()

        if not name or not phone or not email:
            messagebox.showwarning("Ошибка", "Заполните все поля!")
            return

        try:
            self.backend.update_user(user_id, name, phone, email)
            log(f"UI: обновлён пользователь id={user_id}")
            self._refresh_users()
            messagebox.showinfo("Успех", "Пользователь обновлён.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить пользователя:\n{e}")

    def _delete_user(self) -> None:
        """Удаление выбранного пользователя."""
        selection = self.tree_users.selection()
        if not selection:
            messagebox.showwarning("Ошибка", "Выберите пользователя!")
            return

        item = self.tree_users.item(selection[0])
        user_id = item["values"][0]
        user_name = item["values"][1]

        if messagebox.askyesno("Подтверждение", f"Удалить пользователя '{user_name}'?"):
            self.backend.delete_user(user_id)
            log(f"UI: удалён пользователь id={user_id}")
            self._refresh_users()
            messagebox.showinfo("Успех", "Пользователь удалён.")

    def _refresh_users(self) -> None:
        """Обновление таблицы пользователей из базы."""
        for row in self.tree_users.get_children():
            self.tree_users.delete(row)

        users = self.backend.get_users()
        for u in users:
            self.tree_users.insert("", tk.END, values=u)
        log(f"UI: обновлён список пользователей ({len(users)} записей)")

    # ------------------------------------------------------------------
    # Действия: Столики
    # ------------------------------------------------------------------
    def _add_table(self) -> None:
        """Добавление нового столика через интерфейс."""
        try:
            number = int(self.table_number.get().strip())
            seats = int(self.table_seats.get().strip())
        except ValueError:
            messagebox.showwarning("Ошибка", "Числовые поля должны содержать числа!")
            return

        description = self.table_description.get().strip() or None

        try:
            tid = self.backend.create_table(number, seats, description)
            desc_str = description if description else "—"
            messagebox.showinfo("Успех", f"Столик создан (id={tid})")
            log(f"UI: добавлен столик №{number}, мест={seats}, опис.: {desc_str} (id={tid})")
            self.table_number.delete(0, tk.END)
            self.table_seats.delete(0, tk.END)
            self.table_description.delete(0, tk.END)
            self._refresh_tables()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить столик:\n{e}")

    def _update_table(self) -> None:
        """Обновление данных выбранного столика из полей формы."""
        selection = self.tree_tables.selection()
        if not selection:
            messagebox.showwarning("Ошибка", "Выберите столик в списке!")
            return

        item = self.tree_tables.item(selection[0])
        table_id = int(item["values"][0])

        try:
            number = int(self.table_number.get().strip())
            seats = int(self.table_seats.get().strip())
        except ValueError:
            messagebox.showwarning("Ошибка", "Числовые поля должны содержать числа!")
            return

        description = self.table_description.get().strip() or None

        try:
            self.backend.update_table(table_id, number, seats, description)
            log(f"UI: обновлён столик id={table_id}")
            self._refresh_tables()
            messagebox.showinfo("Успех", "Столик обновлён.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить столик:\n{e}")

    def _delete_table(self) -> None:
        """Удаление выбранного столика."""
        selection = self.tree_tables.selection()
        if not selection:
            messagebox.showwarning("Ошибка", "Выберите столик!")
            return

        item = self.tree_tables.item(selection[0])
        table_id = item["values"][0]
        table_number = item["values"][1]

        if messagebox.askyesno("Подтверждение", f"Удалить столик №{table_number}?"):
            self.backend.delete_table(table_id)
            log(f"UI: удалён столик id={table_id}")
            self._refresh_tables()
            messagebox.showinfo("Успех", "Столик удалён.")

    def _refresh_tables(self) -> None:
        """Обновление таблицы столиков из базы."""
        for row in self.tree_tables.get_children():
            self.tree_tables.delete(row)

        tables = self.backend.get_tables()
        for t in tables:
            desc = t[3] if len(t) > 3 else None
            self.tree_tables.insert("", tk.END, values=(t[0], t[1], t[2], desc if desc else "—"))
        log(f"UI: обновлён список столиков ({len(tables)} записей)")

    # ------------------------------------------------------------------
    # Действия: Бронирования
    # ------------------------------------------------------------------
    def _add_booking(self) -> None:
        """Создание бронирования через интерфейс."""
        # Получаем ID из выпадающих списков
        user_combo = self.booking_user_combo.get().strip()
        table_combo = self.booking_table_combo.get().strip()

        if not user_combo or not table_combo:
            messagebox.showwarning("Ошибка", "Выберите пользователя и столик!")
            return

        try:
            user_id = self._parse_user_combo(user_combo)
            table_id = self._parse_table_combo(table_combo)
        except (ValueError, IndexError) as e:
            messagebox.showerror("Ошибка", f"Ошибка при выборе:\n{e}")
            return

        # Раздельные поля: дата (день, месяц, год) и время (часы, минуты)
        start_day = self.booking_start_day.get().strip()
        start_month = self.booking_start_month.get().strip()
        start_year = self.booking_start_year.get().strip()
        start_hour = self.booking_start_hour.get().strip()
        start_minute = self.booking_start_minute.get().strip()

        end_day = self.booking_end_day.get().strip()
        end_month = self.booking_end_month.get().strip()
        end_year = self.booking_end_year.get().strip()
        end_hour = self.booking_end_hour.get().strip()
        end_minute = self.booking_end_minute.get().strip()

        # Проверка что все поля заполнены
        if not all([start_day, start_month, start_year, start_hour, start_minute,
                    end_day, end_month, end_year, end_hour, end_minute]):
            messagebox.showwarning("Ошибка", "Заполните все поля даты и времени!")
            return

        # Формируем строки даты и времени
        start_date_str = f"{start_year}-{start_month.zfill(2)}-{start_day.zfill(2)}"
        start_time_str = f"{start_hour.zfill(2)}:{start_minute.zfill(2)}"
        end_date_str = f"{end_year}-{end_month.zfill(2)}-{end_day.zfill(2)}"
        end_time_str = f"{end_hour.zfill(2)}:{end_minute.zfill(2)}"

        start_time_full = f"{start_date_str} {start_time_str}"
        end_time_full = f"{end_date_str} {end_time_str}"

        # Проверка формата
        try:
            datetime.strptime(start_time_full, "%Y-%m-%d %H:%M")
            datetime.strptime(end_time_full, "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showwarning(
                "Ошибка",
                "Неверный формат!\nДата: ДД-ММ-ГГГГ\nВремя: ЧЧ:ММ",
            )
            return

        # Проверка доступности столика
        if not self.backend.check_table_availability(table_id, start_time_full, end_time_full):
            messagebox.showerror("Ошибка", "Этот столик уже забронирован на выбранное время!")
            return

        # Описание из выпадающего списка
        description = self.booking_description_combo.get().strip()
        if description == "Нет описания" or not description:
            description = None

        try:
            bid = self.backend.create_booking(
                user_id, table_id, start_time_full, end_time_full, description
            )
            desc_str = description if description else "—"
            messagebox.showinfo("Успех", f"Бронирование создано (id={bid})")
            log(f"UI: создано бронирование id={bid}, опис.: {desc_str}")
            self._refresh_bookings()
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать бронирование:\n{e}")

    def _update_booking(self) -> None:
        """Обновление выбранного бронирования из полей формы."""
        selection = self.tree_bookings.selection()
        if not selection:
            messagebox.showwarning("Ошибка", "Выберите бронирование в списке!")
            return

        item = self.tree_bookings.item(selection[0])
        booking_id = int(item["values"][0])

        # Получаем ID из выпадающих списков
        user_combo = self.booking_user_combo.get().strip()
        table_combo = self.booking_table_combo.get().strip()

        log(f"DEBUG update: user_combo={user_combo}, table_combo={table_combo}, table_map={self._table_map}")

        if not user_combo or not table_combo:
            messagebox.showwarning("Ошибка", "Выберите пользователя и столик!")
            return

        try:
            user_id = self._parse_user_combo(user_combo)
            table_id = self._parse_table_combo(table_combo)
        except (ValueError, IndexError) as e:
            messagebox.showerror("Ошибка", f"Ошибка при выборе:\n{e}")
            return

        # Раздельные поля: дата (день, месяц, год) и время (часы, минуты)
        start_day = self.booking_start_day.get().strip()
        start_month = self.booking_start_month.get().strip()
        start_year = self.booking_start_year.get().strip()
        start_hour = self.booking_start_hour.get().strip()
        start_minute = self.booking_start_minute.get().strip()

        end_day = self.booking_end_day.get().strip()
        end_month = self.booking_end_month.get().strip()
        end_year = self.booking_end_year.get().strip()
        end_hour = self.booking_end_hour.get().strip()
        end_minute = self.booking_end_minute.get().strip()

        # Проверка что все поля заполнены
        if not all([start_day, start_month, start_year, start_hour, start_minute,
                    end_day, end_month, end_year, end_hour, end_minute]):
            messagebox.showwarning("Ошибка", "Заполните все поля даты и времени!")
            return

        # Формируем строки даты и времени
        start_date_str = f"{start_year}-{start_month.zfill(2)}-{start_day.zfill(2)}"
        start_time_str = f"{start_hour.zfill(2)}:{start_minute.zfill(2)}"
        end_date_str = f"{end_year}-{end_month.zfill(2)}-{end_day.zfill(2)}"
        end_time_str = f"{end_hour.zfill(2)}:{end_minute.zfill(2)}"

        start_time_full = f"{start_date_str} {start_time_str}"
        end_time_full = f"{end_date_str} {end_time_str}"

        # Проверка формата
        try:
            datetime.strptime(start_time_full, "%Y-%m-%d %H:%M")
            datetime.strptime(end_time_full, "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showwarning(
                "Ошибка",
                "Неверный формат!\nДата: ДД-ММ-ГГГГ\nВремя: ЧЧ:ММ",
            )
            return

        # Проверка доступности столика (исключаем текущее бронирование из проверки)
        current_booking = self.backend.get_booking_by_id(booking_id)
        if current_booking and current_booking.table_id != table_id:
            if not self.backend.check_table_availability(table_id, start_time_full, end_time_full):
                messagebox.showerror("Ошибка", "Этот столик уже забронирован на выбранное время!")
                return

        # Описание из выпадающего списка
        description = self.booking_description_combo.get().strip()
        if description == "Нет описания" or not description:
            description = None

        try:
            self.backend.update_booking(
                booking_id,
                user_id,
                table_id,
                start_time_full,
                end_time_full,
                description,
            )
            log(f"UI: обновлено бронирование id={booking_id}")
            self._refresh_bookings()
            messagebox.showinfo("Успех", "Бронирование обновлено.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить бронирование:\n{e}")

    def _delete_booking(self) -> None:
        """Удаление выбранного бронирования."""
        selection = self.tree_bookings.selection()
        if not selection:
            messagebox.showwarning("Ошибка", "Выберите бронирование!")
            return

        item = self.tree_bookings.item(selection[0])
        booking_id = item["values"][0]

        if messagebox.askyesno("Подтверждение", f"Удалить бронирование #{booking_id}?"):
            self.backend.delete_booking(booking_id)
            log(f"UI: удалено бронирование id={booking_id}")
            self._refresh_bookings()
            messagebox.showinfo("Успех", "Бронирование удалено.")

    def _refresh_bookings(self) -> None:
        """Обновление таблицы бронирований из базы."""
        for row in self.tree_bookings.get_children():
            self.tree_bookings.delete(row)

        bookings = self.backend.get_all_bookings()
        for b in bookings:
            bid = b[0]
            user = b[1]
            table = b[2]
            start = str(b[3])[:19]
            end = str(b[4])[:19]
            desc = b[5] if len(b) > 5 else None
            desc_str = desc if desc else "—"
            self.tree_bookings.insert("", tk.END, values=(bid, user, table, start, end, desc_str))

        # Копируем дату начала в дату конца (первое бронирование или текущую дату)
        if bookings:
            first_start = str(bookings[0][3])[:10]
        else:
            now = datetime.now()
            first_start = now.strftime("%Y-%m-%d")

        parts = first_start.split("-")
        self.booking_start_day.delete(0, tk.END)
        self.booking_start_day.insert(0, parts[2])
        self.booking_start_month.delete(0, tk.END)
        self.booking_start_month.insert(0, parts[1])
        self.booking_start_year.delete(0, tk.END)
        self.booking_start_year.insert(0, parts[0])

        self.booking_end_day.delete(0, tk.END)
        self.booking_end_day.insert(0, parts[2])
        self.booking_end_month.delete(0, tk.END)
        self.booking_end_month.insert(0, parts[1])
        self.booking_end_year.delete(0, tk.END)
        self.booking_end_year.insert(0, parts[0])

        # Обновляем выпадающие списки
        self._populate_user_combo()
        self._populate_table_combo()
        self._populate_description_combo()

        log(f"UI: обновлён список бронирований ({len(bookings)} записей)")

    # ------------------------------------------------------------------
    # Вспомогательные методы
    # ------------------------------------------------------------------
    def _refresh_all(self) -> None:
        """Обновление всех таблиц данных."""
        log("UI: обновление всех данных...")
        self._refresh_users()
        self._refresh_tables()
        self._refresh_bookings()

    # ------------------------------------------------------------------
    # Запуск
    # ------------------------------------------------------------------
    def run(self) -> None:
        """Запускает главный цикл tkinter."""
        self.root.mainloop()


# =============================================================================
# Точка входа
# =============================================================================
if __name__ == "__main__":
    log("=== Запуск системы бронирования ===")

    # Инициализация backend и создание таблиц
    backend = Backend()
    backend.driver.create_tables()
    backend.migrate()
    log("Миграция БД выполнена.")
    log("Подключение к базе данных установлено.")

    # Вывод текущих данных в консоль для демонстрации
    print_bookings(backend.get_all_bookings())
    print_users(backend.get_users())
    print_tables(backend.get_tables())

    # Создание графического интерфейса и запуск
    app = BookingApp(backend)
    app.run()
