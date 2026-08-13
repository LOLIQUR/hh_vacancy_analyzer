import psycopg2
import os
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()

class DBManager:
    def __init__(self):
        self.conn = psycopg2.connect(
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT'),
            database=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD')
        )
        self.cursor = self.conn.cursor()

    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                company_id INTEGER PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                url VARCHAR(255),
                description TEXT
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS vacancies (
                vacancy_id INTEGER PRIMARY KEY,
                company_id INTEGER REFERENCES companies(company_id),
                name VARCHAR(255) NOT NULL,
                salary_from INTEGER,
                salary_to INTEGER,
                currency VARCHAR(10),
                url VARCHAR(255),
                description TEXT
            )
        """)
        self.conn.commit()
        print("✅ Таблицы созданы")

    def close(self):
        self.cursor.close()
        self.conn.close()

    def save_company(self, company_data: Dict[str, Any]):
        self.cursor.execute("""
            INSERT INTO companies (company_id, name, url, description)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (company_id) DO UPDATE
            SET name = EXCLUDED.name, url = EXCLUDED.url, description = EXCLUDED.description
        """, (
            company_data['id'],
            company_data['name'],
            company_data.get('site_url'),
            company_data.get('description')
        ))
        self.conn.commit()

    def save_vacancy(self, vacancy_data: Dict[str, Any]):
        salary = vacancy_data.get('salary', {})
        self.cursor.execute("""
            INSERT INTO vacancies (
                vacancy_id, company_id, name, salary_from, salary_to, currency, url, description
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (vacancy_id) DO UPDATE
            SET name = EXCLUDED.name,
                salary_from = EXCLUDED.salary_from,
                salary_to = EXCLUDED.salary_to,
                currency = EXCLUDED.currency,
                url = EXCLUDED.url,
                description = EXCLUDED.description
        """, (
            vacancy_data['id'],
            vacancy_data['employer']['id'],
            vacancy_data['name'],
            salary.get('from'),
            salary.get('to'),
            salary.get('currency'),
            vacancy_data.get('alternate_url'),
            vacancy_data.get('description')
        ))
        self.conn.commit()

    def get_companies_and_vacancies_count(self):
        """Возвращает список компаний с количеством вакансий."""
        self.cursor.execute("""
            SELECT c.name, COUNT(v.vacancy_id) AS vacancy_count
            FROM companies c
            LEFT JOIN vacancies v ON c.company_id = v.company_id
            GROUP BY c.name
            ORDER BY vacancy_count DESC
        """)
        return self.cursor.fetchall()

    def get_all_vacancies(self):
        """Возвращает список всех вакансий с названием компании, зарплатой и ссылкой."""
        self.cursor.execute("""
            SELECT c.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN companies c ON v.company_id = c.company_id
        """)
        return self.cursor.fetchall()

    def get_avg_salary(self):
        """Возвращает среднюю зарплату по вакансиям (в рублях)."""
        self.cursor.execute("""
            SELECT AVG((salary_from + salary_to) / 2) FROM vacancies WHERE currency = 'RUR'
        """)
        return self.cursor.fetchone()[0]

    def get_vacancies_with_higher_salary(self):
        """Возвращает вакансии с зарплатой выше средней."""
        avg = self.get_avg_salary()
        self.cursor.execute("""
            SELECT * FROM vacancies WHERE (salary_from + salary_to) / 2 > %s
        """, (avg,))
        return self.cursor.fetchall()

    def get_vacancies_with_keyword(self, keyword: str):
        """Возвращает вакансии, в названии которых содержится ключевое слово."""
        self.cursor.execute("""
            SELECT * FROM vacancies WHERE name ILIKE %s
        """, (f'%{keyword}%',))
        return self.cursor.fetchall()
