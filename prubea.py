import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os

# 1. Configuramos la ruta absoluta al archivo JSON para evitar errores de "archivo no encontrado"
# Esto detecta la carpeta donde está este script y busca el archivo ahí
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NOMBRE_ARCHIVO_JSON = "chatbot-con-armando-46f2dc0cf9f0.json"
ruta_json = os.path.join(BASE_DIR, NOMBRE_ARCHIVO_JSON)

print(f"🔍 Buscando credenciales en: {ruta_json}")

# Definimos los permisos
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

# Verificamos si el archivo existe antes de intentar usarlo
# Verificamos si el archivo existe y listamos qué hay ahí
if not os.path.exists(ruta_json):
    print(f"❌ ERROR: No se encontró el archivo '{NOMBRE_ARCHIVO_JSON}'")
    print(f"📍 Estoy buscando en la carpeta: {BASE_DIR}")
    print("📂 Los archivos que SÍ veo en esa carpeta son:")
    archivos_reales = os.listdir(BASE_DIR)
    for f in archivos_reales:
        print(f"   - {f}")
    
    # Verificación extra de seguridad
    if NOMBRE_ARCHIVO_JSON.lower() in [f.lower() for f in archivos_reales]:
        print("\n⚠️ ¡OJO! Veo un archivo con nombre parecido pero quizás tiene espacios o mayúsculas diferentes.")
else:
    # Usamos tu archivo JSON con la ruta completa
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name(ruta_json, scope)
        client = gspread.authorize(creds)
        
        # Intentamos abrir la hoja
        # ESCRIBE AQUÍ EL NOMBRE EXACTO DE TU ARCHIVO DE GOOGLE SHEETS
        nombre_hoja = "REGISTRO CSN ARMANDO"
        hoja = client.open(nombre_hoja).sheet1
        
        # Escribimos una fila de prueba
        hoja.append_row(["Prueba santiago", "Exito", "2026-03-24"])
        print(f"✅ ¡Increíble! Ya se escribió en tu Google Sheet: '{nombre_hoja}'")
        
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"❌ Error: No se encontró la hoja de cálculo con el nombre '{nombre_hoja}'.")
        print("Revisa que el nombre sea exacto y que hayas compartido la hoja con el correo del Service Account.")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
