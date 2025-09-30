import os
import re
import services.airtables_services as at
from services.email_service import send_approval_request_email

PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "http://127.0.0.1:8000")
HR_EMAIL = os.getenv("HR_EMAIL")

def handle_message(message: str, employee_id: str, full_name: str):
    text = message.lower().strip()

    # ✅ Vérifier le solde
    if "holiday balance" in text or "solde" in text:
        balance = at.get_holiday_balance(employee_id)
        if balance is None:
            return f"⚠️ Aucun solde trouvé pour {full_name} ({employee_id})."
        return f"Le solde de congés de {full_name} est de {balance} jours."

    # ✅ Vérifier si c'est une demande de congé
    if "congé" in text or "vacance" in text or text.startswith("request"):
        # Détection du nombre de jours (par ex: "3 jours", "5 days")
        days = 1
        match = re.search(r"(\d+)", text)
        if match:
            days = int(match.group(1))

        # Création de la demande
        req = at.create_holiday_request(employee_id, full_name, days)
        if not req:
            return f"⚠️ Impossible de créer la demande pour {full_name}."

        record_id = req["id"]
        approval_url = f"{PUBLIC_BASE_URL}/request/{record_id}"

        # 🔔 Envoi email RH
        if HR_EMAIL:
            try:
                send_approval_request_email(
                    hr_email=HR_EMAIL,
                    employee_name=full_name,
                    employee_id=employee_id,
                    days=days,
                    remaining=req["fields"].get("remaining_days", 0),
                    approval_url=approval_url
                )
            except Exception as e:
                return f"✅ Demande créée. Lien d’approbation : {approval_url}\n⚠️ Envoi email RH échoué: {e}"

        return f"✅ Demande de {days} jours créée pour {full_name}. En attente d’approbation ici : {approval_url}"

    # ❌ Si rien ne correspond
    return "❓ Je n'ai pas compris, tu peux reformuler ?"
