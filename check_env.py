import os
from dotenv import load_dotenv

load_dotenv()
for name in ["ADZUNA_APP_ID", "ADZUNA_APP_KEY", "DB_URL"]:
    value = os.getenv(name)
    print(name, "->", "MISSING" if value is None else f"found ({len(value)} characters)")