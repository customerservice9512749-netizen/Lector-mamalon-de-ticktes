
from funciones_ocr import extraer_datos_ticket
import os

CARPETA_TICKETS = 'tickets_repartidores'
imagenes = os.listdir(CARPETA_TICKETS)

if imagenes:
    img_path = os.path.join(CARPETA_TICKETS, imagenes[0])
    print(f"Probando con {img_path}...")
    resultado = extraer_datos_ticket(img_path)
    print(f"Resultado: {resultado}")
else:
    print("No hay imágenes para probar.")
