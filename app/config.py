import os 
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "inspecciones_mercado")  

    _jwt_key = (os.getenv("JWT_SECRET_KEY") or "").strip()
    JWT_SECRET_KEY = _jwt_key if _jwt_key else "clave_secreta_para_pasar_la_inspeccion_de_los_pacos_y_no_pagar_coima_en_los_mercados" 
    SECRET_KEY = JWT_SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_HOURS") or 8))