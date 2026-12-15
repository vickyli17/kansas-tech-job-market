import os
import time
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from fetch import fetch

load_dotenv()
engine = create_engine(os.getenv("DB_URL"))

SEARCHES = ["software developer", "data analyst", "QA engineer",
            "software engineer", "junior developer", "data engineer"]
AREAS = ["Wichita", "Overland Park", "Olathe"]
PAGES = 2  # 50 jobs per page

INSERT = text("""
    INSERT INTO jobs (id, title, company, location, state, city, category,
                      contract_type, contract_time, created, salary_min,
                      salary_max, salary_is_predicted, description, url,
                      search_term, search_area)
    VALUES (:id, :title, :company, :location, :state, :city, :category,
            :contract_type, :contract_time, :created, :salary_min,
            :salary_max, :salary_is_predicted, :description, :url,
            :search_term, :search_area)
    ON CONFLICT (id) DO NOTHING
""")


def to_row(job, term, area):
    areas = (job.get("location") or {}).get("area") or []
    return {
        "id": str(job["id"]),
        "title": job.get("title"),
        "company": (job.get("company") or {}).get("display_name"),
        "location": (job.get("location") or {}).get("display_name"),
        "state": areas[1] if len(areas) > 1 else None,
        "city": areas[-1] if len(areas) > 3 else None,
        "category": (job.get("category") or {}).get("label"),
        "contract_type": job.get("contract_type"),
        "contract_time": job.get("contract_time"),
        "created": job.get("created"),
        "salary_min": job.get("salary_min"),
        "salary_max": job.get("salary_max"),
        "salary_is_predicted": str(job.get("salary_is_predicted")) == "1",
        "description": job.get("description"),
        "url": job.get("redirect_url"),
        "search_term": term,
        "search_area": area,
    }


def main():
    total_new = 0
    with engine.begin() as conn:
        for term in SEARCHES:
            for area in AREAS:
                for page in range(1, PAGES + 1):
                    jobs = fetch(term, area, page)
                    if not jobs:
                        break
                    new = 0
                    for job in jobs:
                        result = conn.execute(INSERT, to_row(job, term, area))
                        new += result.rowcount
                    total_new += new
                    print(f"{term} | {area} | page {page}: "
                          f"{len(jobs)} fetched, {new} new")
                    time.sleep(1)  # be polite to the API
    print("Total new jobs saved:", total_new)


if __name__ == "__main__":
    main()