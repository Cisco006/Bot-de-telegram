"""Autoriza el acceso a Google Sheets (solo lectura) y genera token.json.

Se ejecuta UNA vez:  .venv\\Scripts\\python.exe autorizar.py
Se abre el navegador: iniciá sesión con la cuenta que puede ver la hoja
y aceptá el permiso. Después el bot usa token.json y lo renueva solo.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow

BASE_DIR = Path(__file__).resolve().parent
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

load_dotenv(BASE_DIR / ".env")
cliente = BASE_DIR / (os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "").strip() or "oauth-client.json")
token = BASE_DIR / (os.getenv("GOOGLE_TOKEN_FILE", "").strip() or "token.json")

if not cliente.exists():
    raise SystemExit(f"No encuentro {cliente.name}. Copiá el JSON de OAuth a la carpeta del bot.")

flujo = InstalledAppFlow.from_client_secrets_file(str(cliente), SCOPES)
credenciales = flujo.run_local_server(port=0)
token.write_text(credenciales.to_json(), encoding="utf-8")
print(f"Listo. Se guardó {token.name}. Ya podés ejecutar bot.py.")
