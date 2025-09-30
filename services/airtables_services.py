import os
from datetime import date
from pyairtable import Table
from dotenv import load_dotenv

load_dotenv()

AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")

TABLE_PROJECTS = os.getenv("TABLE_PROJECTS", "employee_projects")
TABLE_HOLIDAYS = os.getenv("TABLE_HOLIDAYS", "employee_holidays")
TABLE_REQUESTS = os.getenv("TABLE_REQUESTS", "holiday_requests")

holidays_table = Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, TABLE_HOLIDAYS)
requests_table = Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, TABLE_REQUESTS)


# 🔹 Récup solde congés
def get_holiday_balance(employee_id: str):
    recs = holidays_table.all(formula=f"{{employee_id}}='{employee_id}'")
    if not recs:
        return None
    return recs[0]["fields"].get("remaining_days", 0)


# 🔹 Récup email employé
def get_employee_email(employee_id: str) -> str | None:
    recs = holidays_table.all(formula=f"{{employee_id}}='{employee_id}'")
    if not recs:
        return None
    return recs[0]["fields"].get("email")


# 🔹 Créer une demande de congés
def create_holiday_request(employee_id: str, full_name: str, days: int):
    balance = get_holiday_balance(employee_id)
    if balance is None:
        return None

    employee_email = get_employee_email(employee_id)

    record = requests_table.create({
        "employee_id": employee_id,
        "full_name": full_name,
        "requested_days": days,
        "remaining_days": balance,
        "status": "pending",
        "request_date": str(date.today()),
        **({"email": employee_email} if employee_email else {})
    })

    print("✅ Demande créée:", record)  # debug
    return record


# 🔹 Mettre à jour statut d’une demande
def update_request_status(request_id: str, status: str):
    updated = requests_table.update(request_id, {"status": status})
    print("🔄 update_request_status:", updated)  # debug → doit contenir email si dispo
    return updated


# 🔹 Lire une demande
def get_request(request_id: str):
    return requests_table.get(request_id)
