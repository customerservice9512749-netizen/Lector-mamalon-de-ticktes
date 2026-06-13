import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
import time

# Simulation of the chatbot logic to verify syntax and connection
BASE_DIR = r"c:\Users\Santiago Lizarraga\Downloads\proyecto de chatbot con Armando"
ruta_json = os.path.join(BASE_DIR, "llave.json")

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

try:
    creds = ServiceAccountCredentials.from_json_keyfile_name(ruta_json, scope)
    client = gspread.authorize(creds)
    print("✅ Autenticación exitosa")
    
    # Intenta abrir la hoja
    nombre_hoja = "REGISTRO CSN ARMANDO"
    try:
        sh = client.open(nombre_hoja)
        hoja = sh.sheet1
        print(f"✅ Hoja '{nombre_hoja}' abierta correctamente")
        
        # Prueba de append syntax (sin insertar datos reales si es posible, o insertando un test)
        # test_data = [time.strftime('%d/%m/%Y %H:%M:%S'), "TEST", "TEST_FOLIO", "TEST_DIR", "TEST_REP", "0.00"]
        # hoja.append_row(test_data, value_input_option='USER_ENTERED')
        # print("✅ Prueba de append_row exitosa")
        
    except Exception as e:
        print(f"❌ Error al abrir la hoja: {e}")
except Exception as e:
    print(f"❌ Error de autenticación: {e}")
