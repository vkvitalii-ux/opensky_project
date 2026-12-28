import psycopg2


class DBManager:
    """Класс для управления таблицами, записи и выборки данных из PostgreSQL."""

    def __init__(self, db_params: dict) -> None:
        """Инициализирует подключение к базе данных по переданным параметрам."""
        self.conn = psycopg2.connect(**db_params)
        self.cur = self.conn.cursor()

    def create_tables(self) -> None:
        """Создаёт таблицы countries и aeroplanes, если они ещё не созданы."""
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS countries (
                country_id SERIAL PRIMARY KEY,
                country_name VARCHAR(100) UNIQUE NOT NULL
            );
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS aeroplanes (
                aeroplane_id SERIAL PRIMARY KEY,
                country_id INT REFERENCES countries(country_id)
                    ON DELETE CASCADE,
                callsign VARCHAR(50),
                speed FLOAT,
                origin_country VARCHAR(100),
                altitude FLOAT
            );
        """)
        self.conn.commit()

    def save_country(self, country_name: str) -> int:
        """Сохраняет страну в таблицу countries и возвращает её country_id."""
        self.cur.execute(
            """
            INSERT INTO countries (country_name)
            VALUES (%s)
            ON CONFLICT (country_name)
            DO UPDATE SET country_name = EXCLUDED.country_name
            RETURNING country_id;
            """,
            (country_name,)
        )
        country_id = self.cur.fetchone()[0]
        self.conn.commit()
        return country_id

    def save_aeroplanes(self, country_id: int, aeroplanes: list) -> None:
        """Сохраняет список самолётов для указанной страны в aeroplanes."""
        for aeroplane in aeroplanes:
            callsign = aeroplane[1].strip() if aeroplane[1] else None
            origin_country = aeroplane[2]
            altitude = aeroplane[7]
            speed = aeroplane[9]

            self.cur.execute(
                """
                INSERT INTO aeroplanes (
                    country_id, callsign, speed, origin_country, altitude
                )
                VALUES (%s, %s, %s, %s, %s);
                """,
                (country_id, callsign, speed, origin_country, altitude)
            )
        self.conn.commit()

    def get_countries_and_aeroplanes_count(self) -> list:
        """Возвращает список стран и количество самолётов в каждой из них."""
        self.cur.execute("""
            SELECT c.country_name, COUNT(a.aeroplane_id)
            FROM countries c
            LEFT JOIN aeroplanes a ON c.country_id = a.country_id
            GROUP BY c.country_name
            ORDER BY COUNT(a.aeroplane_id) DESC;
        """)
        return self.cur.fetchall()

    def get_all_aeroplanes(self) -> list:
        """Возвращает полную информацию обо всех воздушных судах."""
        self.cur.execute("""
            SELECT
                c.country_name,
                a.callsign,
                a.speed,
                a.origin_country,
                a.altitude
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id;
        """)
        return self.cur.fetchall()

    def get_avg_speed(self) -> float | None:
        """Возвращает среднюю скорость всех воздушных судов."""
        self.cur.execute("""
            SELECT AVG(speed)
            FROM aeroplanes;
        """)
        result = self.cur.fetchone()
        return round(result[0], 2) if result and result[0] is not None else None

    def get_aeroplanes_with_higher_speed(self) -> list:
        """Возвращает список воздушных судов со скоростью выше средней."""
        self.cur.execute("""
            SELECT
                c.country_name,
                a.callsign,
                a.speed,
                a.origin_country,
                a.altitude
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id
            WHERE a.speed > (SELECT AVG(speed) FROM aeroplanes)
            ORDER BY a.speed DESC;
        """)
        return self.cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list:
        """Возвращает список воздушных судов по ключевому слову."""
        query = """
            SELECT
                c.country_name,
                a.callsign,
                a.speed,
                a.origin_country,
                a.altitude
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id
            WHERE a.callsign ILIKE %s OR a.origin_country ILIKE %s;
        """
        pattern = f"%{keyword}%"
        self.cur.execute(query, (pattern, pattern))
        return self.cur.fetchall()

    def close(self) -> None:
        """Закрывает курсор и соединение с базой данных."""
        self.cur.close()
        self.conn.close()
