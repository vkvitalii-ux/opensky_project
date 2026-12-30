# OpenSky Aeroplanes Tracker

Проект для сбора, хранения и анализа данных о воздушных судах в реальном времени над заданными странами с использованием API Nominatim, OpenSky Network и СУБД PostgreSQL.

## Структура проекта
- `src/api_client.py` — классы для работы с внешними API (Nominatim и OpenSky).
- `src/config.py` — загрузка параметров подключения к БД из переменных окружения.
- `src/db_manager.py` — класс `DBManager` для создания таблиц, сохранения данных и выполнения аналитических SQL-запросов.
- `main.py` — точка входа в программу и консольный интерфейс взаимодействия с пользователем.

## Установка и запуск
1. Клонируйте репозиторий и создайте виртуальное окружение:
   ```bash
   python -m venv .venv
   ```
2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
3. Создайте файл `.env` в корне проекта по примеру:
   ```env
   DB_HOST=localhost
   DB_NAME=postgres
   DB_USER=postgres
   DB_PASSWORD=ваш_пароль
   ```
4. Запустите программу:
   ```bash
   python main.py
   ```