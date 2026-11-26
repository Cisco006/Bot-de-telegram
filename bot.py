import asyncio
import logging
import os
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv
from google.auth.transport.requests import AuthorizedSession, Request
from google.oauth2.credentials import Credentials
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)


BASE_DIR = Path(__file__).resolve().parent
SHEETS_SCOPE = "https://www.googleapis.com/auth/spreadsheets.readonly"
logger = logging.getLogger(__name__)


def leer_filas(spreadsheet_id: str, rango: str, credenciales: Path) -> list[list[str]]:
    credentials = Credentials.from_authorized_user_file(
        str(credenciales), scopes=[SHEETS_SCOPE]
    )
    if not credentials.valid:
        credentials.refresh(Request())
        credenciales.write_text(credentials.to_json(), encoding="utf-8")
    endpoint = (
        "https://sheets.googleapis.com/v4/spreadsheets/"
        f"{quote(spreadsheet_id, safe='')}/values/{quote(rango, safe='')}"
    )
    with AuthorizedSession(credentials) as session:
        respuesta = session.get(endpoint, timeout=15)
        respuesta.raise_for_status()
        return respuesta.json().get("values", [])


def buscar_cd(filas: list[list[str]], cd: str) -> list[tuple[int, list[str]]]:
    # Busca el CD solo en la columna E (índice 4) y devuelve (nº de fila, fila).
    # El rango debe empezar en la fila 1 para que el nº de fila coincida con la hoja.
    return [
        (indice, fila)
        for indice, fila in enumerate(filas, start=1)
        if len(fila) > 4 and fila[4].strip() == cd
    ]


async def actuacion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text("Ingresá el número de actuación.")
    return 0


async def expediente(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    mensaje = update.effective_message
    numero = mensaje.text.strip()
    if not (numero.isascii() and numero.isdecimal() and 1 <= len(numero) <= 7):
        await mensaje.reply_text("Ingresá un CD numérico de 1 a 7 dígitos.")
        return 0

    spreadsheet_id = os.getenv("GOOGLE_SHEET_ID", "").strip()
    rango = os.getenv("GOOGLE_SHEET_RANGE", "").strip()
    archivo = os.getenv("GOOGLE_TOKEN_FILE", "").strip()
    if not (spreadsheet_id and rango and archivo):
        await mensaje.reply_text("Google Sheets todavía no está configurado.")
        return ConversationHandler.END

    try:
        filas = await asyncio.to_thread(
            leer_filas, spreadsheet_id, rango, BASE_DIR / archivo
        )
    except Exception as error:
        logger.warning("Falló la consulta de Sheets (%s).", type(error).__name__)
        await mensaje.reply_text(
            "No pude leer Google Sheets. Revisá las credenciales, el acceso y el rango."
        )
        return ConversationHandler.END

    coincidencias = buscar_cd(filas, numero)
    if not coincidencias:
        await mensaje.reply_text(f"No encontré el CD {numero} en la columna E.")
        return ConversationHandler.END

    respuesta = "\n\n".join(
        " | ".join(
            fila[indice] if indice < len(fila) else ""
            for indice in (1, 2, 3, 4, 17)  # Columnas B, C, D, E y R
        )
        for _, fila in coincidencias
    )
    await mensaje.reply_text(respuesta[:4000])  # límite de Telegram: 4096
    return ConversationHandler.END


async def sheets(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    mensaje = update.effective_message
    spreadsheet_id = os.getenv("GOOGLE_SHEET_ID", "").strip()
    rango = os.getenv("GOOGLE_SHEET_RANGE", "").strip()
    archivo = os.getenv("GOOGLE_TOKEN_FILE", "").strip()
    if not (spreadsheet_id and rango and archivo):
        await mensaje.reply_text("Google Sheets todavía no está configurado.")
        return

    try:
        filas = await asyncio.to_thread(
            leer_filas, spreadsheet_id, rango, BASE_DIR / archivo
        )
    except Exception as error:
        logger.warning("Falló la consulta de Sheets (%s).", type(error).__name__)
        await mensaje.reply_text(
            "No pude leer Google Sheets. Revisá las credenciales, el acceso y el rango."
        )
        return

    total = sum(any(celda != "" for celda in fila) for fila in filas)
    await mensaje.reply_text(f"Conexión correcta. Filas con datos en el rango: {total}.")


def main() -> None:
    load_dotenv(BASE_DIR / ".env")
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Configurá TELEGRAM_BOT_TOKEN en el archivo .env.")

    ids_configurados = os.getenv("TELEGRAM_ALLOWED_USER_IDS", "").split(",")
    ids = [valor.strip() for valor in ids_configurados]
    if any(not (valor.isascii() and valor.isdecimal()) for valor in ids):
        raise SystemExit("Configurá TELEGRAM_ALLOWED_USER_IDS con IDs separados por comas.")

    ids_autorizados = {int(valor) for valor in ids}
    if 0 in ids_autorizados:
        raise SystemExit("Los IDs en TELEGRAM_ALLOWED_USER_IDS deben ser positivos.")

    acceso = filters.ChatType.PRIVATE & filters.User(user_id=ids_autorizados)

    logging.basicConfig(level=logging.WARNING)
    app = Application.builder().token(token).build()
    app.add_handler(
        ConversationHandler(
            entry_points=[CommandHandler("actuacion", actuacion, filters=acceso)],
            states={
                0: [MessageHandler(acceso & filters.TEXT & ~filters.COMMAND, expediente)]
            },
            fallbacks=[],
            allow_reentry=True,
        )
    )
    app.add_handler(CommandHandler("sheets", sheets, filters=acceso))
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
