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
KEEP = r"developer|software|engineer|programmer|data|analyst|qa\b|quality|tester|test |devops|cloud|it |systems|application"
DROP = r"therap|nurse|technologist|physician|driver|mechanic|sales|travel"
title = df["title"].fillna("").str.lower()
df = df[title.str.contains(KEEP) & ~title.str.contains(DROP)].copy()
print("Tech jobs after filtering:", len(df))

# 2. Group jobs into regions using the location text
def region(loc):
    loc = (loc or "").lower()
    if any(c in loc for c in ["sedgwick", "butler", "sumner", "harvey"]):
        return "Wichita area"
    if any(c in loc for c in ["johnson county", "wyandotte", "jackson county", "clay county", "platte"]):
        return "Kansas City area"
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

df.to_csv("jobs_clean.csv", index=False)
by_region.to_csv("skills_by_region.csv")