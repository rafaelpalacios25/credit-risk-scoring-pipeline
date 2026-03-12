import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from dotenv import load_dotenv

def send_email_from_env(subject: str, body: str, attachments=None):
    """
    Envía un correo usando credenciales guardadas en .env
    """

    # 1) Ubicar y cargar el archivo .env
    base_dir = Path(__file__).resolve().parents[1]
    env_path = base_dir / ".env"
    load_dotenv(env_path)

    # 2) Leer variables del .env
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_APP_PASSWORD")
    recipients_raw = os.getenv("EMAIL_RECIPIENTS", "")

    if not sender or not password or not recipients_raw:
        raise ValueError("Faltan EMAIL_SENDER, EMAIL_APP_PASSWORD o EMAIL_RECIPIENTS en .env")

    recipients = [r.strip() for r in recipients_raw.split(",") if r.strip()]

    # 3) Construir el mensaje
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg.set_content(body)

    # 4) Adjuntar archivos si existen
    if attachments:
        for file_path in attachments:
            file_path = Path(file_path)
            if file_path.exists():
                with open(file_path, "rb") as f:
                    msg.add_attachment(
                        f.read(),
                        maintype="application",
                        subtype="octet-stream",
                        filename=file_path.name
                    )

    # 5) Enviar por Gmail SMTP
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)