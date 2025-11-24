from typing import Dict, List
import psycopg2

def create_database(params: Dict, db_name: str):
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(f'DROP DATABASE IF EXISTS {db_name}')
        cur.execute(f'CREATE DATABASE {db_name}')
    conn.close()
    print(f"База {db_name} создана!")

def create_tables(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS employers (
                employer_id VARCHAR(20) PRIMARY KEY,
                name VARCHAR(255),
                industry TEXT,
                url VARCHAR(255)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS vacancies (
                vacancy_id VARCHAR(20) PRIMARY KEY,
                employer_id VARCHAR(20) REFERENCES employers(employer_id),
                title VARCHAR(255),
                description TEXT,
                salary_from INTEGER,
                salary_to INTEGER,
                currency VARCHAR(10),
                url VARCHAR(255)
            )
        """)
    conn.commit()
    print("Таблицы созданы!")

def save_employer_to_db(conn, employer: Dict):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO employers (employer_id, name, industry, url)
            VALUES (%s,%s,%s,%s) ON CONFLICT (employer_id) DO NOTHING
        """, (
            employer["id"],
            employer["name"],
            ', '.join([i['name'] for i in employer.get('industries', [])]) if employer.get('industries') else None,
            employer["alternate_url"]
        ))
    conn.commit()

def save_vacancies_to_db(conn, vacancies: List[Dict], employer_id: str):
    with conn.cursor() as cur:
        for v in vacancies:
            salary = v.get("salary")
            salary_from = salary.get("from") if salary else None
            salary_to = salary.get("to") if salary else None
            currency = salary.get("currency") if salary else None
            cur.execute("""
                INSERT INTO vacancies (vacancy_id, employer_id, title, description, salary_from, salary_to, currency, url)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (vacancy_id) DO NOTHING
            """, (
                v["id"], employer_id, v["name"], v.get("description"), salary_from, salary_to, currency, v["alternate_url"]
            ))
    conn.commit()
