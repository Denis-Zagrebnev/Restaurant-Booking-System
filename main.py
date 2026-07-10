from backend import Backend


def main():
    backend = Backend()

    try:
        booking_id = backend.create_booking(
            1,
            1,
            "2026-07-10 20:00",
            "2026-07-10 21:00"
        )

        print(f"Создана бронь: {booking_id}")

    except Exception as e:
        print(f"Ошибка: {e}")

    finally:
        backend.close()


if __name__ == "__main__":
    main()