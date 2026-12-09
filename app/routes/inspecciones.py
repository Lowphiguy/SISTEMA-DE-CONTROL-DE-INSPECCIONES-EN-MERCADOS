import pymysql
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.auth import role_required
from app.db import get_db_connection

inspecciones_bp = Blueprint("inspecciones", __name__, url_prefix="/api/inspecciones")

ESTADOS_VALIDOS = {
    "pendiente", "en_proceso", "aprobada", "observada", "cerrada",
    "programada", "realizada", "cancelada",
}


def _get_json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "El cuerpo debe ser un JSON válido"}), 400)
    return data, None


def _parse_int(value, field_name):
    try:
        parsed = int(value)
        if parsed <= 0:
            raise ValueError()
        return parsed, None
    except (TypeError, ValueError):
        return None, (jsonify({"error": f"El campo '{field_name}' debe ser un entero positivo"}), 400)


def _serializar_inspeccion(row):
    if not row:
        return None
    item = dict(row)
    if item.get("fecha") is not None:
        item["fecha"] = str(item["fecha"])
    if item.get("hora") is not None:
        item["hora"] = str(item["hora"])
    return item


@inspecciones_bp.get("")
@jwt_required()
def listar_inspecciones():
    estado = (request.args.get("estado") or "").strip().lower()
    id_puesto = request.args.get("idPuesto")
    id_inspector = request.args.get("idInspector")
    fecha = (request.args.get("fecha") or "").strip()

    filtros = []
    params = []

    if estado:
        filtros.append("LOWER(i.estado) = %s")
        params.append(estado)

    if id_puesto:
        parsed_puesto, err = _parse_int(id_puesto, "idPuesto")
        if err:
            return err
        filtros.append("i.idPuesto = %s")
        params.append(parsed_puesto)

    if id_inspector:
        parsed_inspector, err = _parse_int(id_inspector, "idInspector")
        if err:
            return err
        filtros.append("i.idInspector = %s")
        params.append(parsed_inspector)

    if fecha:
        filtros.append("i.fecha = %s")
        params.append(fecha)

    where_sql = f"WHERE {' AND '.join(filtros)}" if filtros else ""

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT
                    i.idInspeccion,
                    i.motivo,
                    i.fecha,
                    i.hora,
                    i.estado,
                    i.idPuesto,
                    p.numeroPuesto,
                    s.nombre AS sectorNombre,
                    i.idInspector,
                    CONCAT(ins.nombres, ' ', ins.apellidos) AS inspectorNombre
                FROM inspeccion i
                INNER JOIN puesto p ON i.idPuesto = p.idPuesto
                INNER JOIN sector s ON p.idSector = s.idSector
                INNER JOIN inspector ins ON i.idInspector = ins.idInspector
                {where_sql}
                ORDER BY i.fecha DESC, i.hora DESC, i.idInspeccion DESC
                """,
                tuple(params),
            )
            filas = cursor.fetchall()
        data = [_serializar_inspeccion(f) for f in filas]
        return jsonify({"data": data, "total": len(data)}), 200
    finally:
        conn.close()


@inspecciones_bp.get("/<int:id_inspeccion>")
@jwt_required()
def obtener_inspeccion(id_inspeccion):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    i.idInspeccion,
                    i.motivo,
                    i.fecha,
                    i.hora,
                    i.estado,
                    i.idPuesto,
                    p.numeroPuesto,
                    s.nombre AS sectorNombre,
                    i.idInspector,
                    CONCAT(ins.nombres, ' ', ins.apellidos) AS inspectorNombre
                FROM inspeccion i
                INNER JOIN puesto p ON i.idPuesto = p.idPuesto
                INNER JOIN sector s ON p.idSector = s.idSector
                INNER JOIN inspector ins ON i.idInspector = ins.idInspector
                WHERE i.idInspeccion = %s
                """,
                (id_inspeccion,),
            )
            inspeccion = cursor.fetchone()
        if not inspeccion:
            return jsonify({"error": "Inspección no encontrada"}), 404
        return jsonify({"data": _serializar_inspeccion(inspeccion)}), 200
    finally:
        conn.close()


@inspecciones_bp.post("")
@role_required("admin", "inspector")
def crear_inspeccion():
    data, err = _get_json_body()
    if err:
        return err

    motivo = (data.get("motivo") or "").strip()
    fecha = (data.get("fecha") or "").strip()
    hora = (data.get("hora") or "").strip()
    estado = (data.get("estado") or "pendiente").strip().lower()

    if not motivo or not fecha or not hora or "idPuesto" not in data or "idInspector" not in data:
        return jsonify({
            "error": "Los campos 'motivo', 'fecha', 'hora', 'idPuesto' e 'idInspector' son obligatorios"
        }), 400

    if estado not in ESTADOS_VALIDOS:
        return jsonify({
            "error": f"Estado inválido. Estados permitidos: {', '.join(sorted(ESTADOS_VALIDOS))}"
        }), 400

    id_puesto, err = _parse_int(data.get("idPuesto"), "idPuesto")
    if err:
        return err

    id_inspector, err = _parse_int(data.get("idInspector"), "idInspector")
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT idPuesto FROM puesto WHERE idPuesto = %s", (id_puesto,))
            if not cursor.fetchone():
                return jsonify({"error": "El puesto especificado no existe"}), 400

            cursor.execute(
                "SELECT idInspector FROM inspector WHERE idInspector = %s",
                (id_inspector,),
            )
            if not cursor.fetchone():
                return jsonify({"error": "El inspector especificado no existe"}), 400

            cursor.execute(
                """
                INSERT INTO inspeccion (motivo, fecha, hora, estado, idPuesto, idInspector)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (motivo, fecha, hora, estado, id_puesto, id_inspector),
            )
            nuevo_id = cursor.lastrowid
            conn.commit()
            cursor.execute(
                """
                SELECT idInspeccion, motivo, fecha, hora, estado, idPuesto, idInspector
                FROM inspeccion
                WHERE idInspeccion = %s
                """,
                (nuevo_id,),
            )
            creada = cursor.fetchone()
        return jsonify({
            "message": "Inspección registrada correctamente",
            "data": _serializar_inspeccion(creada),
        }), 201
    except pymysql.IntegrityError as exc:
        conn.rollback()
        return jsonify({"error": f"Error de integridad o formato en los datos: {exc}"}), 400
    finally:
        conn.close()


@inspecciones_bp.put("/<int:id_inspeccion>")
@role_required("admin", "inspector")
def actualizar_inspeccion(id_inspeccion):
    data, err = _get_json_body()
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idInspeccion, motivo, fecha, hora, estado, idPuesto, idInspector
                FROM inspeccion
                WHERE idInspeccion = %s
                """,
                (id_inspeccion,),
            )
            actual = cursor.fetchone()
            if not actual:
                return jsonify({"error": "Inspección no encontrada"}), 404

            motivo = (
                (data["motivo"] or "").strip()
                if "motivo" in data and data["motivo"] is not None
                else actual["motivo"]
            )
            if not motivo:
                return jsonify({"error": "El campo 'motivo' no puede estar vacío"}), 400

            fecha = (
                str(data["fecha"]).strip()
                if "fecha" in data and data["fecha"] is not None
                else str(actual["fecha"])
            )
            hora = (
                str(data["hora"]).strip()
                if "hora" in data and data["hora"] is not None
                else str(actual["hora"])
            )
            estado = (
                (data["estado"] or "").strip().lower()
                if "estado" in data and data["estado"] is not None
                else actual["estado"]
            )

            if estado not in ESTADOS_VALIDOS:
                return jsonify({
                    "error": f"Estado inválido. Estados permitidos: {', '.join(sorted(ESTADOS_VALIDOS))}"
                }), 400

            if "idPuesto" in data:
                id_puesto, err = _parse_int(data["idPuesto"], "idPuesto")
                if err:
                    return err
                cursor.execute("SELECT idPuesto FROM puesto WHERE idPuesto = %s", (id_puesto,))
                if not cursor.fetchone():
                    return jsonify({"error": "El puesto especificado no existe"}), 400
            else:
                id_puesto = actual["idPuesto"]

            if "idInspector" in data:
                id_inspector, err = _parse_int(data["idInspector"], "idInspector")
                if err:
                    return err
                cursor.execute(
                    "SELECT idInspector FROM inspector WHERE idInspector = %s",
                    (id_inspector,),
                )
                if not cursor.fetchone():
                    return jsonify({"error": "El inspector especificado no existe"}), 400
            else:
                id_inspector = actual["idInspector"]

            cursor.execute(
                """
                UPDATE inspeccion
                SET motivo = %s,
                    fecha = %s,
                    hora = %s,
                    estado = %s,
                    idPuesto = %s,
                    idInspector = %s
                WHERE idInspeccion = %s
                """,
                (motivo, fecha, hora, estado, id_puesto, id_inspector, id_inspeccion),
            )
            conn.commit()
            cursor.execute(
                """
                SELECT idInspeccion, motivo, fecha, hora, estado, idPuesto, idInspector
                FROM inspeccion
                WHERE idInspeccion = %s
                """,
                (id_inspeccion,),
            )
            actualizada = cursor.fetchone()
        return jsonify({
            "message": "Inspección actualizada correctamente",
            "data": _serializar_inspeccion(actualizada),
        }), 200
    except pymysql.IntegrityError as exc:
        conn.rollback()
        return jsonify({"error": f"Error de integridad o formato en los datos: {exc}"}), 400
    finally:
        conn.close()


@inspecciones_bp.delete("/<int:id_inspeccion>")
@role_required("admin", "inspector")
def eliminar_inspeccion(id_inspeccion):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT idInspeccion FROM inspeccion WHERE idInspeccion = %s",
                (id_inspeccion,),
            )
            if not cursor.fetchone():
                return jsonify({"error": "Inspección no encontrada"}), 404

            cursor.execute(
                "SELECT COUNT(*) AS total FROM observacion WHERE idInspeccion = %s",
                (id_inspeccion,),
            )
            if cursor.fetchone()["total"] > 0:
                return jsonify({
                    "error": "No se puede eliminar la inspección porque tiene observaciones registradas"
                }), 400

            cursor.execute(
                "DELETE FROM inspeccion WHERE idInspeccion = %s",
                (id_inspeccion,),
            )
            conn.commit()
        return jsonify({"message": "Inspección eliminada correctamente"}), 200
    finally:
        conn.close()