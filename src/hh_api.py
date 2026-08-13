import requests
from typing import List, Dict, Any

class HHAPI:
    """Класс для работы с API hh.ru."""

    BASE_URL = "https://api.hh.ru"

    def get_companies(self, company_ids: List[int]) -> List[Dict[str, Any]]:
        """
        Получает информацию о компаниях по их ID.
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36"
        }
        companies = []
        for company_id in company_ids:
            url = f"{self.BASE_URL}/employers/{company_id}"
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                companies.append(response.json())
            else:
                print(f"Ошибка при получении компании {company_id}: {response.status_code}")
        return companies

    def get_vacancies(self, company_id: int, per_page: int = 50) -> List[Dict[str, Any]]:
        """
        Получает вакансии компании по её ID.
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36"
        }
        url = f"{self.BASE_URL}/vacancies"
        params = {
            "employer_id": company_id,
            "per_page": per_page,
            "only_with_salary": True
        }
        response = requests.get(url, params=params, headers=headers)
        if response.status_code == 200:
            return response.json().get("items", [])
        else:
            print(f"Ошибка при получении вакансий для компании {company_id}: {response.status_code}")
            return []
