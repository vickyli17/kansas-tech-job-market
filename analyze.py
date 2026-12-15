import os
import re
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.getenv("DB_URL"))
df = pd.read_sql("SELECT * FROM jobs", engine)
print("Total jobs in database:", len(df))

# 1. Keep only tech jobs, based on the title
KEEP = (r"software|developer|programmer|devops|cloud|\bqa\b|quality assurance|"
        r"\btester\b|\btesting\b|data (?:analyst|engineer|scientist)|\bit\b|cyber|"
        r"network|systems? (?:analyst|administrator|engineer)|application|database|"
        r"full.?stack|front.?end|back.?end|"
        r"(?:data|cloud|network|security|systems?|platform|machine learning|ml|ai|"
        r"embedded|firmware|automation|integration|reliability|test|qa) engineer")
DROP = (r"therap|nurse|technologist|physician|driver|mechanic|sales|travel|"
        r"account|financ|recruit|teacher|marketing|civil|structural|"
        r"geotechnical|electrical|mechanical|construction|hvac|"
        r"fulfillment|supply chain|logistics|\bcmm\b|machin|operator")
title = df["title"].fillna("").str.lower()
df = df[title.str.contains(KEEP) & ~title.str.contains(DROP)].copy()
print("Tech jobs after filtering:", len(df))

before = len(df)
df["_key"] = (df["title"].fillna("").str.lower().str.strip() + "|" +
              df["company"].fillna("").str.lower().str.strip())
df = df.drop_duplicates(subset="_key").drop(columns="_key")
print(f"Removed {before - len(df)} duplicate postings, {len(df)} unique jobs remain")

SENIOR = (r"senior|\bsr\b|\blead\b|manager|director|principal|staff|architect|"
          r"head of|vice president|\bvp\b")
ENTRY = (r"junior|\bjr\b|entry|associate|graduate|new grad|early career|"
         r"trainee|\b(?:i|1)\b")

def level(t):
    t = (t or "").lower()
    if re.search(r"\bintern(?:ship)?s?\b", t):
        return "Internship"
    if re.search(SENIOR, t):
        return "Experienced"
    if re.search(ENTRY, t):
        return "Entry-Level"
    return "Not Specified"

df["level"] = df["title"].apply(level)
print(df["level"].value_counts(), "\n")

# 2. Group jobs into regions using the location text
def region(loc):
    loc = (loc or "").lower()
    if any(c in loc for c in ["sedgwick", "butler", "sumner", "harvey"]):
        return "Wichita Area"
    if any(c in loc for c in ["johnson county", "wyandotte", "jackson county", "clay county", "platte"]):
        return "Kansas City Area"
    return "Other"

df["region"] = df["location"].apply(region)
print(df["region"].value_counts(), "\n")

# 3. Count skill mentions in descriptions
SKILLS = ["python", "sql", "javascript", "typescript", "react", "java", "c#", "c++",
          "aws", "azure", "docker", "git", "tableau", "power bi", "excel",
          "linux", "node.js", "flask", "mongodb", "postgresql", "ci/cd",
          "agile", "selenium"]

def has(text, skill):
    pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"
    return bool(re.search(pattern, (text or "").lower()))

for s in SKILLS:
    df[s] = df["description"].apply(lambda t: has(t, s))

overall = (df[SKILLS].mean() * 100).sort_values(ascending=False)
print("Top skills overall (% of tech jobs mentioning):")
print(overall.round(1), "\n")

by_region = df[df["region"] != "Other"].groupby("region")[SKILLS].mean().T * 100
print("By region (%):")
print(by_region.round(1))

DISPLAY = {
    "python": "Python", "sql": "SQL", "javascript": "JavaScript",
    "typescript": "TypeScript", "react": "React", "java": "Java",
    "c#": "C#", "c++": "C++", "aws": "AWS", "azure": "Azure",
    "docker": "Docker", "git": "Git", "tableau": "Tableau",
    "power bi": "Power BI", "excel": "Excel", "linux": "Linux",
    "node.js": "Node.js", "flask": "Flask", "mongodb": "MongoDB",
    "postgresql": "PostgreSQL", "ci/cd": "CI/CD", "agile": "Agile",
    "selenium": "Selenium",
}
overall = overall.rename(index=DISPLAY)
by_region = by_region.rename(index=DISPLAY)

top_cats = ["IT Jobs", "Engineering Jobs"]
df["category"] = df["category"].where(df["category"].isin(top_cats), "Other")
print(df["category"].value_counts(), "\n")

KEEP_COLS = ["id", "title", "company", "location", "city", "state", "region",
             "category", "contract_type", "contract_time", "created",
             "salary_min", "salary_max", "salary_is_predicted", "url",
             "search_term", "level"]

df[KEEP_COLS].to_csv("jobs_clean.csv", index=False)
by_region.rename_axis("skill").to_csv("skills_by_region.csv")
overall.rename_axis("skill").rename("percent").to_csv("skills_overall.csv")
df["region"].value_counts().rename_axis("region").rename("jobs").to_csv("region_counts.csv")