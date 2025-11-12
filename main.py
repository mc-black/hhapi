import json
import time

import requests

url = "https://api.hh.ru/vacancies"


def retry_on_exception(retries: int):
    try:
        pass
    except e:
        pass


def fetch_hh_vacancies(url: str, page: int = 0):
    query_params = {
        "text": "django OR fastapi OR aiohttp OR litestar OR flask",
        "per_page": 100,
        "page": page,
    }
    resp = requests.get(url, query_params)
    if resp.status_code != 200:
        print("Запрос упал с ошибкой", resp.text)
    print(f"Успешно получены вакансии {page=}")
    result = resp.json()
    return result


def fetch_all_hh_vacancies(url: str):
    page = 0
    vacancies_data = []
    while True:
        if page == 20:
            break
        vacancies = fetch_hh_vacancies(url, page)
        time.sleep(0.2)
        if len(vacancies["items"]) == 0:
            break

        vacancies_data.extend(vacancies["items"])
        page += 1

        with open("vacancies.json", "w") as file:
            file.write(json.dumps(vacancies_data, ensure_ascii=False))


def main():
    fetch_all_hh_vacancies(url)


if __name__ == "__main__":
    main()
