from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import requests
from requests.auth import HTTPBasicAuth
import os
import re
import time
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from funciones_ocr import extraer_datos_ticket

app = Flask(__name__)

@app.after_request
def add_header(response):
    response.headers['ngrok-skip-browser-warning'] = 'true'
    return response 

# --- CONFIGURACIÓN DE CREDENCIALES TWILIO ---
ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '') 
AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')

# --- CONFIGURACIÓN DE GOOGLE SHEETS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Asegúrate de que el nombre del JSON sea el exacto de tu carpeta
NOMBRE_ARCHIVO_JSON = "llave.json" 
ruta_json = os.path.join(BASE_DIR, NOMBRE_ARCHIVO_JSON)

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name(ruta_json, scope)
client = gspread.authorize(creds)
# Abre la hoja principal
hoja = client.open("REGISTRO CSN ARMANDO").sheet1

# --- CARPETA TEMPORAL PARA IMÁGENES ---
CARPETA_TICKETS = 'tickets_repartidores'
if not os.path.exists(CARPETA_TICKETS):
    os.makedirs(CARPETA_TICKETS) 

# --- FUNCIÓN PARA GUARDAR EN GOOGLE SHEETS ---
# --- FUNCIÓN PARA GUARDAR EN GOOGLE SHEETS ---
def registrar_en_nube(datos):
    """
    Guarda una lista de datos en la siguiente fila disponible de Google Sheets.
    Usa append_row por ser más rápido y optimizado para evitar duplicados.
    """ 
    try:
        # 1. Contamos cuántas filas tienen texto en la columna A
        # Esto asegura que el salto sea REAL
        filas_ocupadas = len(hoja.col_values(1)) 
        nueva_fila = filas_ocupadas + 1
        
        # 2. Insertamos los datos en esa fila específica
        hoja.insert_row(datos, index=nueva_fila, value_input_option='USER_ENTERED')
        
        print(f"🚀 Salto automático a la fila: {nueva_fila}")
        return True
    except Exception as e:
        print(f"❌ Error al saltar de fila: {e}") 
        try:
            time.sleep(2)
            hoja.append_row(datos, value_input_option='USER_ENTERED')
            print(f"✅ Guardado exitoso tras reintento. Folio: {datos[2]}")
            return True
        except Exception as e2:
            print(f"❌ Falló el reintento de guardado: {e2}")
            return False

@app.route("/bot", methods=['POST', 'GET'])
def bot():
    pie_de_foto = request.form.get('Body', '').strip()
    url_foto = request.form.get('MediaUrl0')
    # Sacamos el nombre del perfil de WhatsApp del repartidor
    nombre_repartidor = request.form.get('ProfileName', 'Desconocido')

    print(f" Mensaje recibido de: {nombre_repartidor}")
    response = MessagingResponse()
    
    if url_foto:
        try:
            # 1. Descargar la imagen
            nombre_archivo = f"ticket_{os.urandom(2).hex()}.jpg"
            ruta_foto = os.path.join(CARPETA_TICKETS, nombre_archivo)
            
            r = requests.get(url_foto, auth=HTTPBasicAuth(ACCOUNT_SID, AUTH_TOKEN))
            if r.status_code == 200:
                with open(ruta_foto, 'wb') as f:
                    f.write(r.content)
                
                time.sleep(1) # Pausa técnica para asegurar que el archivo se cerró

                # 2. Procesar el texto del mensaje (Dirección y Monto)
                # Regex mejorada para capturar montos con decimales y símbolos opcionales
                patron_monto = r'\$?(\d{1,3}(?:[\.,]\d{3})*(?:[\.,]\d{2})?)'
                match_monto = re.search(patron_monto, pie_de_foto)
                
                if match_monto:
                    monto = match_monto.group(1).replace(',', '.') # Normalizar a punto decimal
                    direccion = pie_de_foto.replace(match_monto.group(0), "").strip()
                else:
                    # Intento alternativo por si no hay decimales
                    match_simple = re.search(r'(\d{2,})', pie_de_foto)
                    if match_simple:
                        monto = match_simple.group(1)
                        direccion = pie_de_foto.replace(monto, "").strip()
                    else:
                        monto = "0.00"
                        direccion = pie_de_foto if pie_de_foto else "Sin descripción"
                
                # Limpiar caracteres sobrantes de la dirección
                direccion = re.sub(r'^[,$#\s\-]+|[,$#\s\-]+$', '', direccion).strip()

                # 3. Procesar OCR (Folio y Fecha del ticket físico)
                datos_ocr = extraer_datos_ticket(ruta_foto)
                folio = datos_ocr.get('Folio', 'No detectado')
                fecha_ocr = datos_ocr.get('Fecha', 'No detectada')

                # 4. GUARDAR EN GOOGLE SHEETS
                # Estructura exacta de 7 columnas: [Fecha, Col_7_vacia, Folio, Colonia, Repartidor, Monto, Observaciones_vacia]
                fecha_registro = time.strftime('%d/%m/%Y')
                nuevo_registro = [fecha_registro, "", folio, direccion, nombre_repartidor, monto, ""]
                
                exito = registrar_en_nube(nuevo_registro)

                # 5. Responder al repartidor 
                if exito:
                    msg = (f" *REGISTRO EXITOSO*\n"
                        f"--------------------------\n"
                        f" *Repartidor:* {nombre_repartidor}\n"
                        f" *Folio:* {folio}\n"
                        f" *Colonia:* {direccion}\n"
                        f" *Monto:* ${monto}\n"
                        f"--------------------------\n"
                        f"Los datos se guardaron correctamente")
                else:
                    msg = (f"ERROR DE REGISTRO\n"
                        f"--------------------------\n"
                        f"Hubo un problema al guardar en la nube.\n"
                        f"Por favor, contacta a soporte o intenta de nuevo.")
                
                response.message(msg)
                if exito:
                    print(f"✅ Proceso completo: Folio {folio}")
                else:
                    print(f"❌ Proceso incompleto: Error en Nube para Folio {folio}")
            else:
                response.message("❌ Error al descargar imagen de Twilio.")
        except Exception as e:
            print(f"⚠️ Error interno: {e}")
            response.message(f"⚠️ Hubo un error al procesar: {e}")
    else:
        response.message("Hola! Por favor envía la foto del ticket y en el pie de foto escribe: Colonia y Monto.")

    return str(response)

if __name__ == "__main__":
    app.run(port=5000)