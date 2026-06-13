import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

# --- DIRECTORIOS BASE ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
TICKETS_DIR = os.path.join(DATA_DIR, 'tickets')

# Asegurar que existan los directorios
os.makedirs(TICKETS_DIR, exist_ok=True)

# --- CREDENCIALES TWILIO ---
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')

# --- CONFIGURACIÓN GOOGLE SHEETS ---
GOOGLE_SHEETS_JSON = os.path.join(BASE_DIR, 'config', 'llave.json')
SPREADSHEET_NAME = "REGISTRO CSN ARMANDO"

# --- OTROS ---
PORT = int(os.getenv('PORT', 5000))
