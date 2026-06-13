import pytesseract
import cv2
import os
import re 

# Intentar configurar la ruta de tesseract si existe en Windows
TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def extraer_datos_ticket(ruta_imagen):
    """
    Extrae Folio y Fecha de una imagen de ticket usando múltiples intentos de procesamiento.
    """
    try:
        if not os.path.exists(ruta_imagen):
            print(f" ERROR: El archivo {ruta_imagen} no existe.")
            return {"Fecha": "No detectada", "Folio": "No detectado"}

        img_bgr = cv2.imread(ruta_imagen)
        if img_bgr is None:
            print(f" ERROR: No se pudo leer la imagen en {ruta_imagen}")
            return {"Fecha": "Error", "Folio": "Error"}

        # Escalar si es muy pequeña para mejorar OCR
        h, w = img_bgr.shape[:2]
        if w < 1000: 
            img_bgr = cv2.resize(img_bgr, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

        gris = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        
        intentos_procesamiento = [
            # Intento 1: Umbral Adaptativo (Mejor para luz desigual)
            lambda g: cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2),
            # Intento 2: Otsu (Mejor para contraste uniforme)
            lambda g: cv2.threshold(g, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1],
            # Intento 3: Solo Gris (Tesseract a veces prefiere esto)
            lambda g: g
        ]

        datos = {"Fecha": "No detectada", "Folio": "No detectado"}
        
        for i, procesar in enumerate(intentos_procesamiento):
            img_proc = procesar(gris)
            config_ocr = '--psm 3' if i == 0 else '--psm 6'
            texto = pytesseract.image_to_string(img_proc, lang='spa', config=config_ocr)

            # --- BÚSQUEDA DE FECHA ---
            if datos['Fecha'] == "No detectada":
                match_fecha = re.search(r'(\d{2}/\d{2}/\d{4})', texto)
                if match_fecha:
                    datos['Fecha'] = match_fecha.group(1)

            # --- BÚSQUEDA DE FOLIO ---
            match_folio = re.search(r'\b([A-Z]\d{5,9})\b', texto)
            if not match_folio:
                match_folio = re.search(r'FOLIO[\s\.\:Nº°#]*([A-Z0-9]{5,12})', texto, re.IGNORECASE)

            if match_folio:
                folio_found = match_folio.group(1).upper()
                # Corrección visual común: 8 por B al inicio
                if folio_found.startswith('8') and len(folio_found) >= 6:
                    folio_found = 'B' + folio_found[1:]
                datos['Folio'] = folio_found
                
                # Si ya tenemos la fecha, salimos
                if datos['Fecha'] != "No detectada":
                    break

        print(f" OCR finalizado para {os.path.basename(ruta_imagen)}: {datos}")
        return datos

    except Exception as e:
        print(f" EXCEPCIÓN en extraer_datos_ticket: {e}")
        return {"Fecha": "Error", "Folio": "Error"}
