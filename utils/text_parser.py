import re

def parsear_mensaje(texto):
    """
    Analiza el texto del mensaje para extraer:
    - Monto
    - Folio (si el usuario lo escribió)
    - Dirección/Colonia
    """
    texto = texto.strip()
    datos = {
        "monto": "00",
        "folio": None,
        "direccion": "Sin descripción" 
    }

    if not texto:
        return datos

    # 1. Extraer Folio del texto (Ejemplo: B123456 o Folio: B123456)
    # Patrón: Letra seguida de 5 a 9 dígitos
    match_folio = re.search(r'\b([A-Z]\d{5,10})\b', texto.upper())
    if not match_folio:
        # Intento con palabra "Folio"
        match_folio = re.search(r'FOLIO[\s\.\:Nº°#]*([A-Z0-9]{5,12})', texto, re.IGNORECASE)
    
    if match_folio:
        datos["folio"] = match_folio.group(1).upper()
        # Limpiar el folio del texto para que no estorbe en la dirección
        texto = texto.replace(match_folio.group(0), "").strip()

    # 2. Extraer Monto
    patron_monto = r'(\d{1,3}(?:[\.,]\d{3})*(?:[\.,]\d{2})?)'
    match_monto = re.search(patron_monto, texto)
    
    if match_monto:
        monto_raw = match_monto.group(1)
        datos["monto"] = monto_raw.replace(',', '.')
        # Quitar el monto del texto
        texto = texto.replace(match_monto.group(0), "").replace("$", "").strip()
    
    # 3. Lo que sobra suele ser la dirección
    direccion_limpia = re.sub(r'^[,$#\s\-]+|[,$#\s\-]+$', '', texto).strip()
    if direccion_limpia:
        datos["direccion"] = direccion_limpia

    return datos
