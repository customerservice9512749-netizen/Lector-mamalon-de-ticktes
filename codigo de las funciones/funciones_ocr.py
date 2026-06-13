from numpy import number
import pytesseract
import re
import cv2
import os
import time

tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(tesseract_path):
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

def extraer_datos_ticket(ruta_imagen):
    try:
        time.sleep(1) 
        img = cv2.imread(ruta_imagen)
        if img is None:
            return {"Fecha": "Error", "Folio": "Error"}

        # Pre-procesamiento para máxima nitidez
        gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gris = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
        
        texto = pytesseract.image_to_string(gris, lang='spa', config='--psm 3')

        datos = {"Fecha": "No detectada", "Folio": "No detectado"}

        # --- 1. BÚSQUEDA DE FECHA ---
        match_fecha = re.search(r'(\b\d{2}/\d{2}/\d{4}\b)', texto)
        if match_fecha:
            datos['Fecha'] = match_fecha.group(1)

        # --- 2. BÚSQUEDA DE FOLIO (CUALQUIER LETRA + NÚMEROS) ---
        # Busca patrones como B268848, A100200, etc.
        match_folio = re.search(r'\b([A-Z]\d{5,8})\b', texto)
        
        if not match_folio:
            # Intento 2: Cerca de la palabra Folio
            match_folio = re.search(r'FOLIO[\s\.\:Nº°#]*([A-Z0-9]{5,10})', texto, re.IGNORECASE)

        if match_folio:
            folio_final = match_folio.group(1).upper()
            # Corrección visual de B por 8
            if folio_final.startswith('8') and len(folio_final) >= 6:
                folio_final = 'B' + folio_final[1:]
            datos['Folio'] = folio_final
        
        return datos

    except Exception as e:
        return {"Fecha": "Error", "Folio": "Error"}
