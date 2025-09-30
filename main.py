from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from services import agents, airtables_services as at
from services.email_service import send_employee_result_email

app = FastAPI()

@app.post("/chat")
async def chat(request: dict):
    message = request.get("message")
    employee_id = request.get("employee_id", "ILI001")
    full_name = request.get("full_name", "Iliass Achehboun")
    reply = agents.handle_message(message, employee_id, full_name)
    return {"reply": reply}

@app.get("/request/{request_id}", response_class=HTMLResponse)
async def approval_page(request_id: str):
    html = f"""
    <h2>Holiday Request Approval</h2>
    <p>Request ID: {request_id}</p>
    <form method="post" action="/request/{request_id}/decision">
        <button name="status" value="approved">Approve</button>
        <button name="status" value="rejected">Reject</button>
    </form>
    """
    return html

@app.post("/request/{request_id}/decision", response_class=HTMLResponse)
async def approval_decision(request_id: str, status: str = Form(...)):
    try:
        updated = at.update_request_status(request_id, status)

        fields = updated.get("fields", {})
        employee_name = fields.get("full_name", "Employé")
        days = fields.get("requested_days", 0)
        remaining = fields.get("remaining_days", 0)
        employee_email = fields.get("email")

        if not employee_email and "employee_id" in fields:
            try:
                employee_email = at.get_employee_email(fields["employee_id"])
            except Exception:
                employee_email = None

        if employee_email:
            try:
                send_employee_result_email(
                    employee_email=employee_email,
                    employee_name=employee_name,
                    status=status,
                    days=days,
                    remaining=remaining
                )
                email_info = f" Un email a été envoyé à {employee_name} ({employee_email})."
            except Exception as e:
                email_info = f" Email non envoyé : {e}"
        else:
            email_info = "ℹ Aucun email disponible pour cet employé."

        html = f"""
        <html>
            <head><title>Holiday Request Decision</title></head>
            <body>
                <h2>Décision enregistrée</h2>
                <p>La demande <b>{request_id}</b> est maintenant : <b>{status.upper()}</b></p>
                <p>{email_info}</p>
                <a href="/docs">⬅ Retour à l’API</a>
            </body>
        </html>
        """
        return HTMLResponse(content=html)

    except Exception as e:
        return HTMLResponse(f"<h3> Erreur : {e}</h3>", status_code=500)
