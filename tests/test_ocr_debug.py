
from funciones_ocr import extraer_datos_ticket
import os

CARPETA_TICKETS = 'tickets_repartidores'
if not os.path.exists(CARPETA_TICKETS):
    print(f"Carpeta {CARPETA_TICKETS} no existe.")
else:
    imagenes = [f for f in os.listdir(CARPETA_TICKETS) if f.endswith('.jpg')]
    if imagenes:
        for img_name in imagenes[:3]:
            img_path = os.path.join(CARPETA_TICKETS, img_name)
            print(f"--- Probando con {img_path} ---")
            try:
                resultado = extraer_datos_ticket(img_path)
                print(f"Resultado: {resultado}")
            except Exception as e:
                print(f"Error procesando {img_name}: {e}")
    else:
        print("No hay imágenes .jpg en la carpeta.")
