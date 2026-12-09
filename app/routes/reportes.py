from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.db import get_db_connection

reportes_bp = Blueprint("reportes", __name__, url_prefix="/api/reportes")


def _filtros():
    """Filtros opcionales: idSector, estado, desde, hasta (fechas AAAA-MM-DD)."""
    where, params = [], []
    id_sector = (request.args.get("idSector") or "").strip()
    if id_sector:
        try:
            params.append(int(id_sector))
        except ValueError:
            return None, None, (jsonify({"error": "idSector debe ser un número"}), 400)
        where.append("p.idSector = %s")
    estado = (request.args.get("estado") or "").strip().lower()
    if estado:
        where.append("LOWER(i.estado) = %s")
        params.append(estado)
    for nombre, operador in (("desde", ">="), ("hasta", "<=")):
        valor = (request.args.get(nombre) or "").strip()
        if valor:
            where.append(f"i.fecha {operador} %s")
            params.append(valor)
    return ("WHERE " + " AND ".join(where)) if where else "", params, None


@reportes_bp.get("/inspecciones")
@jwt_required()
def reporte_inspecciones():
    where, params, err = _filtros()
    if err:
        return err
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT i.idInspeccion, i.fecha, i.hora, i.motivo, i.estado,
                       p.numeroPuesto, s.nombre AS sectorNombre,
                       CONCAT(ins.nombres, ' ', ins.apellidos) AS inspectorNombre,
                       COUNT(o.idObservacion) AS totalObservaciones,
                       CAST(COALESCE(SUM(CASE WHEN o.estado <> 'corregida' THEN 1 ELSE 0 END), 0) AS UNSIGNED) AS observacionesPendientes
                FROM inspeccion i
                INNER JOIN puesto p ON i.idPuesto = p.idPuesto
                INNER JOIN sector s ON p.idSector = s.idSector
                INNER JOIN inspector ins ON i.idInspector = ins.idInspector
                LEFT JOIN observacion o ON o.idInspeccion = i.idInspeccion
                {where}
                GROUP BY i.idInspeccion, i.fecha, i.hora, i.motivo, i.estado,
                         p.numeroPuesto, s.nombre, ins.nombres, ins.apellidos
                ORDER BY i.fecha DESC, i.hora DESC
                """,
                tuple(params),
            )
            filas = cur.fetchall()
        for f in filas:
            f["fecha"] = str(f["fecha"])
            f["hora"] = str(f["hora"])
        return jsonify({"data": filas, "total": len(filas)}), 200
    finally:
        conn.close()


@reportes_bp.get("/resumen")
@jwt_required()
def resumen():
    consultas = {
        "porSector": """SELECT s.nombre AS sector, COUNT(i.idInspeccion) AS total
                        FROM sector s
                        LEFT JOIN puesto p ON p.idSector = s.idSector
                        LEFT JOIN inspeccion i ON i.idPuesto = p.idPuesto
                        GROUP BY s.idSector, s.nombre ORDER BY total DESC""",
        "porEstado": "SELECT estado, COUNT(*) AS total FROM inspeccion GROUP BY estado ORDER BY total DESC",
        "observacionesPorEstado": "SELECT estado, COUNT(*) AS total FROM observacion GROUP BY estado ORDER BY total DESC",
        "observacionesPorGravedad": "SELECT gravedad, COUNT(*) AS total FROM observacion GROUP BY gravedad ORDER BY total DESC",
    }
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            datos = {}
            for clave, sql in consultas.items():
                cur.execute(sql)
                datos[clave] = cur.fetchall()
            cur.execute("SELECT COUNT(*) AS total FROM observacion WHERE estado <> 'corregida' AND fechaLimite < CURDATE()")
            datos["observacionesVencidas"] = cur.fetchone()["total"]
        return jsonify(datos), 200
    finally:
        conn.close()
