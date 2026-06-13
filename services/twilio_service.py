import requests
from requests.auth import HTTPBasicAuth
import os
import time
from twilio.rest import Client
from config.settings import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TICKETS_DIR

class TwilioService:
    def __init__(self):
        # Inicializar el cliente de Twilio para enviar mensajes activos
        self.client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        # El número de WhatsApp de Twilio suele venir del mensaje entrante, 
        # pero para enviar mensajes proactivos necesitamos saber de qué número enviarlos.
        # Por ahora lo dejaremos como parámetro.
        self.from_number = "whatsapp:+14155238886" # Número Sandbox por defecto

    def enviar_mensaje(self, to, body):
        """
        Envía un mensaje proactivo vía WhatsApp.
        """
        try:
            message = self.client.messages.create(
                from_=self.from_number,
                body=body,
                to=to
            )
            print(f" Mensaje enviado a {to}: {body}")
            return message.sid
        except Exception as e:
            print(f" ERROR al enviar mensaje proactivo: {e}")
            return None

    @staticmethod
    def descargar_imagen(url_foto):
        """
        Descarga una imagen desde Twilio con reintentos y autenticación básica.
        """
        nombre_archivo = f"ticket_{os.urandom(2).hex()}.jpg"
        ruta_foto = os.path.join(TICKETS_DIR, nombre_archivo)
        
        exito_descarga = False
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows        NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        for intento in range(2):
            print(f" Intento de descarga {intento + 1}...")
            try:
                # Intento con Auth
                r = requests.get(url_foto, auth=HTTPBasicAuth(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN), headers=headers, timeout=15)
                if r.status_code == 200:
                    with open(ruta_foto, 'wb') as f:
                        f.write(r.content)
                    exito_descarga = True
                    break
                
                # Intento Directo
                r = requests.get(url_foto, headers=headers, timeout=15)
                if r.status_code == 200:
                    with open(ruta_foto, 'wb') as f:
                        f.write(r.content)
                    exito_descarga = True
                    break
                
                print(f" Fallo descarga. Status: {r.status_code}")
            except Exception as ex:
                print(f" Error en intento {intento + 1}: {ex}")
            
            time.sleep(1)

        return ruta_foto if exito_descarga else None
