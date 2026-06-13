import gspread
from oauth2client.service_account import ServiceAccountCredentials
import time
from config.settings import GOOGLE_SHEETS_JSON, SPREADSHEET_NAME

class SheetsService:
    def __init__(self):
        self.scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        self.client = None
        self.hoja = None
        self._conectar()

    def _conectar(self):
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_JSON, self.scope)
            self.client = gspread.authorize(creds)
            self.hoja = self.client.open(SPREADSHEET_NAME).sheet1
            print(" Conexión exitosa a Google Sheets.")
        except Exception as e:
            print(f" ERROR al conectar con Google Sheets: {e}")

    def registrar_datos(self, datos):
        """
        Guarda los datos en Google Sheets con reintento simple.
        """
        if not self.hoja:
            self._conectar()
            if not self.hoja: return False

        try:
            self.hoja.append_row(datos, value_input_option='USER_ENTERED')
            print(f" REGISTRO EXITOSO: Folio {datos[2]}")
            return True
        except Exception as e:
            print(f" ERROR al guardar (reintentando...): {e}")
            try:
                time.sleep(2)
                self.hoja.append_row(datos, value_input_option='USER_ENTERED')
                return True
            except Exception as e2:
                print(f" Fallo reintento de guardado: {e2}")
                return False
