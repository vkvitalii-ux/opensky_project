from config import get_db_params
from src.api_client import NominatimAPI, OpenSkyAPI
from src.db_manager import DBManager


def load_initial_data(db_manager: DBManager) -> None:
    """Загружает координаты 10 стран и данные о самолётах в базу данных."""
    countries = [
        "Russia",
        "Germany",
        "France",
        "Italy",
        "Spain",
        "United Kingdom",
        "Turkey",
        "Brazil",
        "Japan",
        "Canada",
    ]

    nominatim = NominatimAPI()
    opensky = OpenSkyAPI()

    print("Начинаем загрузку данных по странам и воздушным судам...")
    for country in countries:
        print(f"Обработка страны: {country}...")
        bbox = nominatim.get_data(country)
        if not bbox:
            print(f" Не удалось получить координаты для {country}.")
            continue

        country_id = db_manager.save_country(country)
        aeroplanes = opensky.get_data(bbox)
        db_manager.save_aeroplanes(country_id, aeroplanes)
        print(f" Сохранено воздушных судов: {len(aeroplanes)}")


def user_interaction(db_manager: DBManager) -> None:
    """Обеспечивает консольное меню для взаимодействия пользователя с БД."""
    while True:
        print("\nВыберите действие:")
        print("1 — Список стран и количество самолётов в каждой из них")
        print("2 — Список всех воздушных судов")
        print("3 — Средняя скорость всех воздушных судов")
        print("4 — Список воздушных судов со скоростью выше средней")
        print("5 — Поиск воздушных судов по ключевому слову")
        print("0 — Выход")

        choice = input("Введите номер пункта: ").strip()

        if choice == "1":
            rows = db_manager.get_countries_and_aeroplanes_count()
            for country_name, count in rows:
                print(f"{country_name}: {count} шт.")

        elif choice == "2":
            rows = db_manager.get_all_aeroplanes()
            for row in rows:
                print(
                    f"Страна: {row[0]} | Позывной: {row[1]} | "
                    f"Скорость: {row[2]} м/с | Регистрация: {row[3]} | "
                    f"Высота: {row[4]} м"
                )

        elif choice == "3":
            avg_speed = db_manager.get_avg_speed()
            if avg_speed is not None:
                print(f"Средняя скорость воздушных судов: {avg_speed} м/с")
            else:
                print("В базе нет данных о скорости воздушных судов.")

        elif choice == "4":
            rows = db_manager.get_aeroplanes_with_higher_speed()
            for row in rows:
                print(
                    f"Страна: {row[0]} | Позывной: {row[1]} | "
                    f"Скорость: {row[2]} м/с | Регистрация: {row[3]} | "
                    f"Высота: {row[4]} м"
                )

        elif choice == "5":
            keyword = input("Введите ключевое слово (позывной или страну): ").strip()
            rows = db_manager.get_aeroplanes_with_keyword(keyword)
            if not rows:
                print("По вашему запросу ничего не найдено.")
            for row in rows:
                print(
                    f"Страна: {row[0]} | Позывной: {row[1]} | "
                    f"Скорость: {row[2]} м/с | Регистрация: {row[3]} | "
                    f"Высота: {row[4]} м"
                )

        elif choice == "0":
            print("Работа программы завершена.")
            break

        else:
            print("Неверный ввод. Пожалуйста, выберите пункт от 0 до 5.")


def main() -> None:
    """Точка входа в программу."""
    db_params = get_db_params()
    db_manager = DBManager(db_params)

    try:
        db_manager.create_tables()
        load_initial_data(db_manager)
        user_interaction(db_manager)
    finally:
        db_manager.close()


if __name__ == "__main__":
    main()