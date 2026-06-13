from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import time

# Importes locales
from config.settings import PORT
from services.twilio_service import TwilioService
from services.ocr_service import extraer_datos_ticket
from services.sheets_service import SheetsService
from utils.text_parser import parsear_mensaje

app = Flask(__name__)
sheets = SheetsService()
twilio_messenger = TwilioService() # Instancia para mensajes activos

@app.after_request
def add_header(response):
    response.headers['ngrok-skip-browser-warning'] = 'true'
    return response 

@app.route("/bot", methods=['POST', 'GET'])
def bot():
    cuerpo_mensaje = request.form.get('Body', '').strip()
    url_foto = request.form.get('MediaUrl0')
    nombre_repartidor = request.form.get('ProfileName', 'Desconocido')
    usuario_id = request.form.get('From') # El número de WhatsApp del repartidor
    twilio_number = request.form.get('To') # El número del bot (para responder correctamente)
    
    # Actualizar el número de origen en el servicio para este mensaje
    if twilio_number:
        twilio_messenger.from_number = twilio_number

    print(f"\n--- MENSAJE DE: {nombre_repartidor} ({usuario_id}) ---")
    
    # 1. Parsear texto del mensaje
    datos_texto = parsear_mensaje(cuerpo_mensaje)
    
    folio_final = datos_texto.get("folio")
    monto_final = datos_texto.get("monto")
    direccion_final = datos_texto.get("direccion")
    
    # Si detectamos que hay una foto, avisamos al usuario que estamos trabajando
    if url_foto:
        twilio_messenger.enviar_mensaje(usuario_id, "📸 ¡Foto recibida! Dame un momento para procesar los datos...")
        
        print(" Iniciando descarga y OCR...")
        ruta_foto = twilio_messenger.descargar_imagen(url_foto)
        
        if ruta_foto:
            # Notificar que estamos analizando (opcional, para sentirlo vivo)
            # twilio_messenger.enviar_mensaje(usuario_id, "🔍 Analizando ticket...")
            
            datos_ocr = extraer_datos_ticket(ruta_foto)
            folio_ocr = datos_ocr.get('Folio')
            
            if folio_ocr and folio_ocr not in ["No detectado", "Error"]:
                folio_final = folio_ocr
            elif not folio_final:
                folio_final = "No detectado"
        else:
            twilio_messenger.enviar_mensaje(usuario_id, "❌ Tuve problemas para descargar la foto. Por favor, intenta enviarla de nuevo.")
            return str(MessagingResponse()) # Respuesta vacía de TwiML para terminar el webhook

    # Si no hay foto y no hay folio en el texto, saludamos
    if not url_foto and not folio_final:
        resp = MessagingResponse()
        resp.message("¡Hola! Para registrar un ticket, envía la *FOTO* y escribe la *Colonia* y el *Monto*.\n\n"
                     "Si la foto no se lee bien, puedes escribir el *Folio* en el mensaje.")
        return str(resp)

    # 2. VALIDACIÓN Y PREPARACIÓN
    alertas = []
    if not folio_final or folio_final == "No detectado":
        alertas.append("⚠️ *No pudimos leer el Folio automáticamente.* Si el ticket está borroso, por favor escríbelo.")
    
    if monto_final == "00":
        alertas.append("⚠️ *No detectamos el Monto.* Recuerda escribir el precio en el mensaje.")

    if direccion_final == "Sin descripción":
        alertas.append("⚠️ *No detectamos la Colonia.* Escribe el lugar de entrega.")

    # 3. GUARDAR EN GOOGLE SHEETS
    fecha_registro = time.strftime('%d/%m/%Y')
    nuevo_registro = [fecha_registro, "", folio_final, direccion_final, nombre_repartidor, monto_final, ""]
    
    exito_nube = sheets.registrar_datos(nuevo_registro)

    # 4. RESPUESTA FINAL
    response = MessagingResponse()
    if exito_nube:
        res_msg = (f"✅ *REGISTRO EXITOSO*\n"
                f"--------------------------\n"
                f"👤*Repartidor:* {nombre_repartidor}\n"
                f"📄*Folio:* {folio_final}\n"
                f"📍*Colonia:* {direccion_final}\n"
                f"💰*Monto:* ${monto_final}\n"
                f"--------------------------\n")
        
        if alertas:
            res_msg += "\n*Ojo con esto:*\n" + "\n".join(alertas)
        else:
            res_msg += "¡Todo perfecto! Los datos ya están en la nube."
    else:
        res_msg = (f"❌ *HUBO UN PROBLEMA*\n"
                f"No pudimos conectar con la base de datos. Avisa a tu supervisor pero quédate con tu ticket.")

    response.message(res_msg) 
    return str(response)  

if __name__ == "__main__": 
    app.run(port=PORT, debug=True) 
