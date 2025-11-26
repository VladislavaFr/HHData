from typing import Dict, List, Optional
import psycopg2


class DBConnection:
    """Класс для управления подключением к БД PostgreSQL"""

    def __init__(self, db_params: Dict):
        """
        Инициализация подключения.

        :param db_params: Словарь с параметрами подключения
        """
        try:
            self.conn = psycopg2.connect(**db_params)
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            self.conn = None

    def close(self):
        """Закрытие подключения к БД"""
        if self.conn:
            self.conn.close()


class DBManager:
    """Класс для работы с таблицами и SQL-запросами"""

    def __init__(self, connection: DBConnection):
        """
        Инициализация менеджера БД.

        :param connection: Экземпляр DBConnection
        """
        if not connection.conn:
            raise ValueError("Нет подключения к базе данных")
        self.conn = connection.conn

    def get_companies_and_vacancies_count(self) -> List[tuple]:
        """Список компаний и количество вакансий"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, COUNT(v.vacancy_id)
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.name
                ORDER BY COUNT(v.vacancy_id) DESC
            """)
            return cur.fetchall()

    def get_all_vacancies(self) -> List[tuple]:
        """Список всех вакансий с компанией, зарплатой и ссылкой"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.title, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                ORDER BY e.name
            """)
            return cur.fetchall()

    def get_avg_salary(self) -> Optional[float]:
        """Средняя зарплата по вакансиям"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT AVG(
                    (COALESCE(salary_from, salary_to) + COALESCE(salary_to, salary_from))/2
                ) FROM vacancies
                WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL
            """)
            result = cur.fetchone()
            return result[0] if result else None

    def get_vacancies_with_higher_salary(self) -> List[tuple]:
        """Вакансии с зарплатой выше средней"""
        avg_salary = self.get_avg_salary()
        if avg_salary is None:
            return []

        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.title, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE ((COALESCE(salary_from, salary_to) + COALESCE(salary_to, salary_from))/2) > %s
                ORDER BY ((COALESCE(salary_from, salary_to) + COALESCE(salary_to, salary_from))/2) DESC
            """, (avg_salary,))
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[tuple]:
        """Поиск вакансий по ключевому слову"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.title, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE LOWER(v.title) LIKE LOWER(%s)
                ORDER BY e.name
            """, (f"%{keyword}%",))
            return cur.fetchall()
