import os
from pyairtable import Table
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
TABLE_PROJECTS = os.getenv("TABLE_PROJECTS")
TABLE_HOLIDAYS = os.getenv("TABLE_HOLIDAYS")
TABLE_REQUESTS = os.getenv("TABLE_REQUESTS")

print("🔑 API KEY:", AIRTABLE_API_KEY[:10], "...")
print("📂 BASE ID:", AIRTABLE_BASE_ID)

# Test lecture dans la table holidays
table = Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, TABLE_HOLIDAYS)

print("📥 Lecture des 5 premières lignes de employee_holidays...")
records = table.all(max_records=5)
for r in records:
    print(r["fields"])
