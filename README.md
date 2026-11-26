# Bot de Telegram en Python

- `/actuacion` pide un número de actuación y devuelve un expediente ficticio. Por ejemplo, `123` devuelve `EXP-123`.
- `/sheets` lee un rango de Google Sheets y devuelve la cantidad de filas con datos. Podés reutilizar `leer_filas` en `bot.py` cuando quieras agregar la búsqueda.

## Activar el bot en Telegram

1. Abrí [@BotFather](https://t.me/BotFather) y mandale `/newbot`.
2. Elegí un nombre visible y un nombre de usuario único que termine en `bot`. Copiá el token que te entrega BotFather.
3. Desde PowerShell, en la carpeta del proyecto, ejecutá estos comandos. Usá Python 3.10 o superior.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

4. Abrí `.env` y pegá el token después de `TELEGRAM_BOT_TOKEN=`. Guardá el archivo y ejecutá el bot.

   ```powershell
   .\.venv\Scripts\python.exe bot.py
   ```

5. Abrí el enlace a tu bot que te dio BotFather, tocá **Iniciar** y enviá `/actuacion`. Cuando te pida el número, enviá `123` para probar. El bot responde mientras el programa está en ejecución.
6. Para agregar los comandos al menú, enviá `/setcommands` a BotFather, elegí tu bot y pegá estas dos líneas.

   ```text
   actuacion - Consultar un expediente por número de actuación
   sheets - Probar la conexión a Google Sheets
   ```

## Configurar Google Sheets

1. En Google Cloud, elegí o creá un proyecto y habilitá la [API de Google Sheets](https://console.cloud.google.com/apis/library/sheets.googleapis.com).
2. Creá una [cuenta de servicio con una clave JSON](https://developers.google.com/workspace/guides/create-credentials). Guardá el archivo junto a `bot.py` con el nombre `google-service-account.json`.
3. En tu hoja de cálculo, abrí **Compartir**, agregá el correo `client_email` del JSON y dale acceso de **Lector**.
4. Completá estos valores en `.env`. El ID es la parte de la URL entre `/d/` y `/edit`. Cambiá `Hoja 1` por el nombre exacto de tu pestaña.

   ```dotenv
   GOOGLE_APPLICATION_CREDENTIALS=google-service-account.json
   GOOGLE_SHEET_ID=pega_el_id_de_tu_hoja
   GOOGLE_SHEET_RANGE="'Hoja 1'!A1:C10"
   ```

5. Reiniciá el bot con `Ctrl+C` y volvé a ejecutar `.\.venv\Scripts\python.exe bot.py`. Enviá `/sheets` para probar la lectura.

Guardá el token y la clave JSON en privado. Si más adelante agregás respuestas con datos privados, restringí el comando a los usuarios autorizados.
