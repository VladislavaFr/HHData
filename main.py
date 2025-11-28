import os
from dotenv import load_dotenv
import psycopg2

from src.api import HeadHunterApi
from src.db_manager import DBManager, DBConnection
from src.saver import create_database, create_tables, save_employer_to_db, save_vacancies_to_db


def main():
    load_dotenv()
    db_params = {
        "host": os.getenv("DB_HOST"),
        "database": "postgres",
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD")
    }
    db_name = os.getenv("DB_NAME")

    # Создание базы
    create_database(db_params, db_name)

    db_params["database"] = db_name
    conn = psycopg2.connect(**db_params)
    create_tables(conn)

    # Загружаем данные
    hh = HeadHunterApi()
    with open("data/employer_ids.txt") as f:
        for emp_id in f.read().splitlines():
            emp_data = hh.get_employer(emp_id)
            if emp_data:
                save_employer_to_db(conn, emp_data)
                vacs = hh.get_vacancies(emp_id)
                save_vacancies_to_db(conn, vacs, emp_id)

    conn.close()


def user_interface():
    load_dotenv()
    db_params = {
        "host": os.getenv("DB_HOST"),
        "database": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD")
    }
    connection = DBConnection(db_params)
    if not connection.conn:
        return

    db = DBManager(connection)

    while True:
        print("""
1. Компании и количество вакансий
2. Все вакансии
3. Средняя зарплата
4. Вакансии выше средней зарплаты
5. Поиск вакансий по слову
6. Выход
""")
        choice = input("> ").strip()
        if choice == "1":
            for name, count in db.get_companies_and_vacancies_count():
                print(f"{name}: {count} вакансий")
        elif choice == "2":
            for e, t, s_from, s_to, cur, url in db.get_all_vacancies():
                salary = f"{s_from or '-'} - {s_to or '-'} {cur}" if s_from or s_to else "-"
                print(f"{e} | {t} | {salary} | {url}")
        elif choice == "3":
            avg = db.get_avg_salary()
            print(f"Средняя зарплата: {avg:.2f}" if avg else "Нет данных")
        elif choice == "4":
            for e, t, s_from, s_to, cur, url in db.get_vacancies_with_higher_salary():
                salary = f"{s_from or '-'} - {s_to or '-'} {cur}" if s_from or s_to else "-"
                print(f"{e} | {t} | {salary} | {url}")
        elif choice == "5":
            keyword = input("Введите ключевое слово: ").strip()
            for e, t, s_from, s_to, cur, url in db.get_vacancies_with_keyword(keyword):
                salary = f"{s_from or '-'} - {s_to or '-'} {cur}" if s_from or s_to else "-"
                print(f"{e} | {t} | {salary} | {url}")
        elif choice == "6":
            break
        else:
            print("Неверный выбор!")


if __name__ == "__main__":
    main()
    user_interface()
