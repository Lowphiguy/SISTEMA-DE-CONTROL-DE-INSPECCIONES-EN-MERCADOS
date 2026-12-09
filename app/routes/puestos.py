import pymysql
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.auth import role_required
from app.db import get_db_connection

puestos_bp = Blueprint("puestos", __name__, url_prefix="/api/puestos")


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
        return None, (
            jsonify({"error": f"El campo '{field_name}' debe ser un entero positivo"}),
            400,
        )


@puestos_bp.get("")
@jwt_required()
def listar_puestos():
    id_sector = request.args.get("idSector")
    id_comerciante = request.args.get("idComerciante")
    buscar = (request.args.get("buscar") or "").strip()

    filtros = []
    params = []

    if id_sector:
        parsed_sector, err = _parse_int(id_sector, "idSector")
        if err:
            return err
        filtros.append("p.idSector = %s")
        params.append(parsed_sector)

    if id_comerciante:
        parsed_com, err = _parse_int(id_comerciante, "idComerciante")
        if err:
            return err
        filtros.append("p.idComerciante = %s")
        params.append(parsed_com)

    if buscar:
        like = f"%{buscar}%"
        filtros.append(
            "(p.numeroPuesto LIKE %s OR p.actividad LIKE %s OR p.ubicacion LIKE %s)"
        )
        params.extend([like, like, like])

    where_sql = f"WHERE {' AND '.join(filtros)}" if filtros else ""

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT
                    p.idPuesto,
                    p.numeroPuesto,
                    p.actividad,
                    p.ubicacion,
                    p.horario,
                    p.idSector,
                    s.nombre AS sectorNombre,
                    p.idComerciante,
                    CONCAT(c.nombres, ' ', c.apellidos) AS comercianteNombre,
                    c.ci AS comercianteCi
                FROM puesto p
                INNER JOIN sector s ON p.idSector = s.idSector
                INNER JOIN comerciante c ON p.idComerciante = c.idComerciante
                {where_sql}
                ORDER BY p.idPuesto ASC
                """,
                tuple(params),
            )
            puestos = cursor.fetchall()
        return jsonify({"data": puestos, "total": len(puestos)}), 200
    finally:
        conn.close()


@puestos_bp.get("/<int:id_puesto>")
@jwt_required()
def obtener_puesto(id_puesto):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    p.idPuesto,
                    p.numeroPuesto,
                    p.actividad,
                    p.ubicacion,
                    p.horario,
                    p.idSector,
                    s.nombre AS sectorNombre,
                    p.idComerciante,
                    CONCAT(c.nombres, ' ', c.apellidos) AS comercianteNombre,
                    c.ci AS comercianteCi
                FROM puesto p
                INNER JOIN sector s ON p.idSector = s.idSector
                INNER JOIN comerciante c ON p.idComerciante = c.idComerciante
                WHERE p.idPuesto = %s
                """,
                (id_puesto,),
            )
            puesto = cursor.fetchone()
        if not puesto:
            return jsonify({"error": "Puesto no encontrado"}), 404
        return jsonify({"data": puesto}), 200
    finally:
        conn.close()


@puestos_bp.post("")
@role_required("admin")
def crear_puesto():
    data, err = _get_json_body()
    if err:
        return err

    numero_puesto = (data.get("numeroPuesto") or "").strip()
    actividad = (data.get("actividad") or "").strip() or None
    ubicacion = (data.get("ubicacion") or "").strip() or None
    horario = (data.get("horario") or "").strip() or None

    if not numero_puesto or "idSector" not in data or "idComerciante" not in data:
        return jsonify({
            "error": "Los campos 'numeroPuesto', 'idSector' e 'idComerciante' son obligatorios"
        }), 400

    id_sector, err = _parse_int(data.get("idSector"), "idSector")
    if err:
        return err

    id_comerciante, err = _parse_int(data.get("idComerciante"), "idComerciante")
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT idSector FROM sector WHERE idSector = %s", (id_sector,))
            if not cursor.fetchone():
                return jsonify({"error": "El sector especificado no existe"}), 400

            cursor.execute(
                "SELECT idComerciante FROM comerciante WHERE idComerciante = %s",
                (id_comerciante,),
            )
            if not cursor.fetchone():
                return jsonify({"error": "El comerciante especificado no existe"}), 400

            cursor.execute(
                """
                INSERT INTO puesto (numeroPuesto, actividad, ubicacion, horario, idSector, idComerciante)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (numero_puesto, actividad, ubicacion, horario, id_sector, id_comerciante),
            )
            nuevo_id = cursor.lastrowid
            conn.commit()
            cursor.execute(
                """
                SELECT idPuesto, numeroPuesto, actividad, ubicacion, horario, idSector, idComerciante
                FROM puesto
                WHERE idPuesto = %s
                """,
                (nuevo_id,),
            )
            creado = cursor.fetchone()
        return jsonify({"message": "Puesto creado correctamente", "data": creado}), 201
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({
            "error": "No se pudo crear el puesto (posible código duplicado o referencia inválida)"
        }), 400
    finally:
        conn.close()


@puestos_bp.put("/<int:id_puesto>")
@role_required("admin")
def actualizar_puesto(id_puesto):
    data, err = _get_json_body()
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idPuesto, numeroPuesto, actividad, ubicacion, horario, idSector, idComerciante
                FROM puesto
                WHERE idPuesto = %s
                """,
                (id_puesto,),
            )
            actual = cursor.fetchone()
            if not actual:
                return jsonify({"error": "Puesto no encontrado"}), 404

            numero_puesto = (
                (data["numeroPuesto"] or "").strip()
                if "numeroPuesto" in data and data["numeroPuesto"] is not None
                else actual["numeroPuesto"]
            )
            if not numero_puesto:
                return jsonify({"error": "El campo 'numeroPuesto' no puede estar vacío"}), 400

            actividad = (
                (data["actividad"] or "").strip() or None
                if "actividad" in data
                else actual["actividad"]
            )
            ubicacion = (
                (data["ubicacion"] or "").strip() or None
                if "ubicacion" in data
                else actual["ubicacion"]
            )
            horario = (
                (data["horario"] or "").strip() or None
                if "horario" in data
                else actual["horario"]
            )

            if "idSector" in data:
                id_sector, err = _parse_int(data["idSector"], "idSector")
                if err:
                    return err
                cursor.execute("SELECT idSector FROM sector WHERE idSector = %s", (id_sector,))
                if not cursor.fetchone():
                    return jsonify({"error": "El sector especificado no existe"}), 400
            else:
                id_sector = actual["idSector"]

            if "idComerciante" in data:
                id_comerciante, err = _parse_int(data["idComerciante"], "idComerciante")
                if err:
                    return err
                cursor.execute(
                    "SELECT idComerciante FROM comerciante WHERE idComerciante = %s",
                    (id_comerciante,),
                )
                if not cursor.fetchone():
                    return jsonify({"error": "El comerciante especificado no existe"}), 400
            else:
                id_comerciante = actual["idComerciante"]

            cursor.execute(
                """
                UPDATE puesto
                SET numeroPuesto = %s,
                    actividad = %s,
                    ubicacion = %s,
                    horario = %s,
                    idSector = %s,
                    idComerciante = %s
                WHERE idPuesto = %s
                """,
                (
                    numero_puesto,
                    actividad,
                    ubicacion,
                    horario,
                    id_sector,
                    id_comerciante,
                    id_puesto,
                ),
            )
            conn.commit()
            cursor.execute(
                """
                SELECT idPuesto, numeroPuesto, actividad, ubicacion, horario, idSector, idComerciante
                FROM puesto
                WHERE idPuesto = %s
                """,
                (id_puesto,),
            )
            actualizado = cursor.fetchone()
        return jsonify({"message": "Puesto actualizado correctamente", "data": actualizado}), 200
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Error de integridad al actualizar el puesto"}), 400
    finally:
        conn.close()


@puestos_bp.delete("/<int:id_puesto>")
@role_required("admin")
def eliminar_puesto(id_puesto):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT idPuesto FROM puesto WHERE idPuesto = %s", (id_puesto,))
            if not cursor.fetchone():
                return jsonify({"error": "Puesto no encontrado"}), 404

            cursor.execute(
                "SELECT COUNT(*) AS total FROM inspeccion WHERE idPuesto = %s",
                (id_puesto,),
            )
            if cursor.fetchone()["total"] > 0:
                return jsonify({
                    "error": "No se puede eliminar el puesto porque tiene inspecciones registradas"
                }), 400

            cursor.execute("DELETE FROM puesto WHERE idPuesto = %s", (id_puesto,))
            conn.commit()
        return jsonify({"message": "Puesto eliminado correctamente"}), 200
    finally:
        conn.close()