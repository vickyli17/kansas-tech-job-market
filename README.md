# Kansas Tech Job Market Tracker

A data pipeline and dashboard that collects tech job postings from the Adzuna API and compares the Wichita and Kansas City (Overland Park/Olathe) job markets.

![Dashboard](dashboard.png)

[View the full dashboard (PDF)](Job_Market_Dashboard.pdf)

## Question

What skills and experience levels do tech employers in Wichita and the Kansas City area ask for, and how do the two markets compare?

## Findings

- **186 unique tech jobs** analyzed: 92 in the Wichita area and 94 in the Kansas City area.
- **Power BI, SQL and Tableau** appeared most often in job descriptions. Wichita postings mentioned Power BI and Tableau more often, while SQL appeared more often in Kansas City postings.
- **Only 8 of 186 jobs (about 4%) were labeled entry-level** by title. 105 were experienced-level, 64 did not state a level and 9 were internships.
- Most jobs fall in the IT (136) and Engineering (36) categories.

## How it works

1. `fetch.py` and `load.py` pull postings from the Adzuna API and store them in PostgreSQL, skipping duplicates.
2. `analyze.py` filters to tech jobs by title, removes duplicate postings, labels experience level and region, and counts skill mentions.
3. Power BI visualizes the results.

## Tools

Python (requests, pandas, SQLAlchemy), PostgreSQL, Power BI, Git/GitHub.

## Limitations

- Adzuna returns shortened job descriptions, so skill percentages are lower bounds and are best used to compare skills with each other.
- Experience level is inferred from job titles, so many jobs are "Not Specified."
- Skill counts rest on a small sample, so small differences are not meaningful.
- Duplicate postings were removed by matching title and company, which may occasionally merge distinct openings.

## Setup

1. Install Python and PostgreSQL, then create a database named `jobs`.
2. Run `pip install -r requirements.txt`.
3. Create a `.env` file with `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` and `DB_URL` (use `postgresql+psycopg2://...`).
4. Create the `jobs` table (see the SQL in `load.py`'s column list), then run `python load.py` and `python analyze.py`.

Data: [The Adzuna API](https://www.adzuna.com)