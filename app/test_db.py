from app.db import get_db_connection

conn = get_db_connection()
try:
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS total_puestos FROM puesto;")
        resultado = cursor.fetchone()
        print("Conexión exitosa. Puestos registrados:", resultado["total_puestos"])
finally:
    conn.close()