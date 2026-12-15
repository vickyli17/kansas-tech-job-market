import os
import requests
from dotenv import load_dotenv

load_dotenv()

URL = "https://api.adzuna.com/v1/api/jobs/us/search/{page}"


def fetch(what, where, page=1):
    params = {
        "app_id": os.getenv("ADZUNA_APP_ID"),
        "app_key": os.getenv("ADZUNA_APP_KEY"),
        "what": what,
        "where": where,
        "results_per_page": 50,
    }
    print("Params being sent:", [k for k, v in params.items() if v])
    response = requests.get(
        URL.format(page=page),
        params=params,
        headers={"Accept": "application/json"},
        timeout=30,
    )
    if not response.ok:
        print("Status:", response.status_code)
        print("Message:", response.text[:200])
    response.raise_for_status()
    return response.json()["results"]


if __name__ == "__main__":
    jobs = fetch("software developer", "Wichita, KS")
    print("Jobs returned:", len(jobs))
    if jobs:
        print("Fields:", list(jobs[0].keys()))
        print("First title:", jobs[0].get("title"))
        print("Company:", jobs[0].get("company"))
        print("Location:", jobs[0].get("location"))