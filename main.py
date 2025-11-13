import json
import time
from dataclasses import asdict, dataclass
from os import wait

import requests
from requests.exceptions import HTTPError, Timeout

url = "https://api.hh.ru/vacancies"


@dataclass
class VacancyData:
    name: str
    salary: dict | None
    url: str


def retry_on_exception(retries: int):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for i in range(retries):
                try:
                    result = func(*args, **kwargs)
                    print("ok")
                    break
                except Exception as e:
                    print(f"attempt {i+1} of {retries} failed")
                    print(f"{e.__class__.__name__}")
                    time.sleep(2)
            else:
                result = {"result": "failed"}
            return result

        return wrapper

    return decorator


@retry_on_exception(retries=3)
def fetch_hh_vacancies(url: str, page: int = 0):
    query_params = {
        "text": "fastapi OR flask",
        "per_page": 100,
        "page": page,
    }
    try:
        resp = requests.get(url, query_params, timeout=7.0)
    except Timeout as e:
        print("Истек таймаут на запрос")
        raise e
    if resp.status_code != 200:
        print("Запрос упал с ошибкой", resp.text)
        raise HTTPError
    print(f"Успешно получены вакансии {page=}")
    result = resp.json()
    time.sleep(0.2)
    return result


def fetch_all_hh_vacancies(url: str):
    vacancies_data = []
    page = 0
    vacancies = fetch_hh_vacancies(url, page)
    pages = vacancies["pages"]
    while True:
        for item in vacancies["items"]:
            vacancy_item = VacancyData(
                name=item["name"],
                salary=item["salary"],
                url=item["url"],
            )
            vacancies_data.append(vacancy_item)
        # vacancies_data.extend(vacancies["items"])
        page += 1
        pages = vacancies["pages"]
        if page >= pages:
            break
        vacancies = fetch_hh_vacancies(url, page)

    vacancies_dict = [asdict(vacancy_item) for vacancy_item in vacancies_data]
    with open("vacancies.json", "w") as file:
        file.write(json.dumps(vacancies_dict, ensure_ascii=False))


def main():
    fetch_all_hh_vacancies(url)


if __name__ == "__main__":
    main()
