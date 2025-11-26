import requests
from typing import Optional, List, Dict


class HeadHunterApi:
    """Класс для работы с API hh.ru"""

    def __init__(self):
        self.base_url = "https://api.hh.ru/"
        self.headers = {"User-Agent": "HHData-App"}

    def get_employer(self, employer_id: str) -> Optional[Dict]:
        """
        Получение данных о работодателе по ID.

        :param employer_id: ID работодателя
        :return: Словарь с данными работодателя или None при ошибке
        """
        url = f"{self.base_url}employers/{employer_id}"
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            print(f"Получение данных о работодателе: {data.get('name')}")
            return data
        except requests.RequestException as e:
            print(f"Ошибка при получении работодателя {employer_id}: {e}")
            return None

    def get_vacancies(self, employer_id: str) -> List[Dict]:
        """
        Получение всех вакансий работодателя.

        :param employer_id: ID работодателя
        :return: Список вакансий
        """
        vacancies = []
        page = 0
        while True:
            params = {"employer_id": employer_id, "page": page, "per_page": 100}
            try:
                response = requests.get(f"{self.base_url}vacancies", headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                vacancies.extend(data["items"])
                if page >= data["pages"] - 1:
                    break
                page += 1
            except requests.RequestException as e:
                print(f"Ошибка при получении вакансий работодателя {employer_id}: {e}")
                break
        return vacancies