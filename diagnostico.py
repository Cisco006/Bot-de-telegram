"""Muestra el error EXACTO al leer Google Sheets. No imprime claves ni tokens."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

import bot  # usa la misma funcion leer_filas que el bot

sheet_id = os.getenv("GOOGLE_SHEET_ID", "").strip()
rango = os.getenv("GOOGLE_SHEET_RANGE", "").strip()
token = BASE_DIR / (os.getenv("GOOGLE_TOKEN_FILE", "").strip() or "token.json")

print("Carpeta:", BASE_DIR)
print("token.json existe:", token.exists())
print("ID de la hoja:", f"{len(sheet_id)} caracteres (empieza con {sheet_id[:4]}...)" if sheet_id else "VACIO")
print("Rango:", rango or "VACIO")

if token.exists():
    datos = json.loads(token.read_text(encoding="utf-8"))
    print("Permisos del token:", datos.get("scopes"))
    print("Tiene refresh_token:", bool(datos.get("refresh_token")))

print("\nProbando lectura...")
try:
    filas = bot.leer_filas(sheet_id, rango, token)
    print(f"OK: se leyeron {len(filas)} filas.")
    if filas:
        print("Columnas en la primera fila:", len(filas[0]))
except Exception as error:
    print("ERROR:", type(error).__name__)
    print("Detalle:", error)
    respuesta = getattr(error, "response", None)
    if respuesta is not None:
        print("Codigo HTTP:", respuesta.status_code)
        print("Respuesta de Google:", respuesta.text[:600])
