import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
import time
from chatbot import registrar_en_nube, hoja

# Mock data
test_data = [time.strftime('%d/%m/%Y'), "", "TEST_RES", "TEST_LOC", "TEST_USER", "0.00", ""]

print("--- Iniciando prueba de registrar_en_nube ---")
res = registrar_en_nube(test_data)
print(f"Resultado de la función: {res}")

if res is True:
    print("✅ LA FUNCIÓN DEVUELVE TRUE CORRECTAMENTE")
else:
    print("❌ LA FUNCIÓN NO DEVUELVE TRUE (Revisa el código)")
