import pymysql
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.auth import role_required
from app.db import get_db_connection

comerciantes_bp = Blueprint("comerciantes", __name__, url_prefix="/api/comerciantes")


def _get_json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "El cuerpo debe ser un JSON válido"}), 400)
    return data, None


@comerciantes_bp.get("")
@jwt_required()
def listar_comerciantes():
    buscar = (request.args.get("buscar") or "").strip()
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if buscar:
                like = f"%{buscar}%"
                cursor.execute(
                    """
                    SELECT idComerciante, nombres, apellidos, ci, telefono
                    FROM comerciante
                    WHERE nombres LIKE %s OR apellidos LIKE %s OR ci LIKE %s
                    ORDER BY idComerciante ASC
                    """,
                    (like, like, like),
                )
            else:
                cursor.execute(
                    """
                    SELECT idComerciante, nombres, apellidos, ci, telefono
                    FROM comerciante
                    ORDER BY idComerciante ASC
                    """
                )
            comerciantes = cursor.fetchall()
        return jsonify({"data": comerciantes, "total": len(comerciantes)}), 200
    finally:
        conn.close()


@comerciantes_bp.get("/<int:id_comerciante>")
@jwt_required()
def obtener_comerciante(id_comerciante):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idComerciante, nombres, apellidos, ci, telefono
                FROM comerciante
                WHERE idComerciante = %s
                """,
                (id_comerciante,),
            )
            comerciante = cursor.fetchone()
        if not comerciante:
            return jsonify({"error": "Comerciante no encontrado"}), 404
        return jsonify({"data": comerciante}), 200
    finally:
        conn.close()


@comerciantes_bp.post("")
@role_required("admin")
def crear_comerciante():
    data, err = _get_json_body()
    if err:
        return err

    nombres = (data.get("nombres") or "").strip()
    apellidos = (data.get("apellidos") or "").strip()
    ci = (data.get("ci") or "").strip()
    telefono = (data.get("telefono") or "").strip() or None

    if not nombres or not apellidos or not ci:
        return jsonify({
            "error": "Los campos 'nombres', 'apellidos' y 'ci' son obligatorios"
        }), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO comerciante (nombres, apellidos, ci, telefono)
                VALUES (%s, %s, %s, %s)
                """,
                (nombres, apellidos, ci, telefono),
            )
            nuevo_id = cursor.lastrowid
            conn.commit()
            cursor.execute(
                """
                SELECT idComerciante, nombres, apellidos, ci, telefono
                FROM comerciante
                WHERE idComerciante = %s
                """,
                (nuevo_id,),
            )
            creado = cursor.fetchone()
        return jsonify({"message": "Comerciante creado correctamente", "data": creado}), 201
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Ya existe un comerciante registrado con ese CI"}), 400
    finally:
        conn.close()


@comerciantes_bp.put("/<int:id_comerciante>")
@role_required("admin")
def actualizar_comerciante(id_comerciante):
    data, err = _get_json_body()
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idComerciante, nombres, apellidos, ci, telefono
                FROM comerciante
                WHERE idComerciante = %s
                """,
                (id_comerciante,),
            )
            actual = cursor.fetchone()
            if not actual:
                return jsonify({"error": "Comerciante no encontrado"}), 404

            nombres = (
                (data["nombres"] or "").strip()
                if "nombres" in data and data["nombres"] is not None
                else actual["nombres"]
            )
            apellidos = (
                (data["apellidos"] or "").strip()
                if "apellidos" in data and data["apellidos"] is not None
                else actual["apellidos"]
            )
            ci = (
                (data["ci"] or "").strip()
                if "ci" in data and data["ci"] is not None
                else actual["ci"]
            )
            telefono = (
                (data["telefono"] or "").strip() or None
                if "telefono" in data
                else actual["telefono"]
            )

            if not nombres or not apellidos or not ci:
                return jsonify({
                    "error": "'nombres', 'apellidos' y 'ci' no pueden estar vacíos"
                }), 400

            cursor.execute(
                """
                UPDATE comerciante
                SET nombres = %s, apellidos = %s, ci = %s, telefono = %s
                WHERE idComerciante = %s
                """,
                (nombres, apellidos, ci, telefono, id_comerciante),
            )
            conn.commit()
            cursor.execute(
                """
                SELECT idComerciante, nombres, apellidos, ci, telefono
                FROM comerciante
                WHERE idComerciante = %s
                """,
                (id_comerciante,),
            )
            actualizado = cursor.fetchone()
        return jsonify({"message": "Comerciante actualizado correctamente", "data": actualizado}), 200
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Ya existe un comerciante registrado con ese CI"}), 400
    finally:
        conn.close()


@comerciantes_bp.delete("/<int:id_comerciante>")
@role_required("admin")
def eliminar_comerciante(id_comerciante):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT idComerciante FROM comerciante WHERE idComerciante = %s",
                (id_comerciante,),
            )
            if not cursor.fetchone():
                return jsonify({"error": "Comerciante no encontrado"}), 404

            cursor.execute(
                "SELECT COUNT(*) AS total FROM puesto WHERE idComerciante = %s",
                (id_comerciante,),
            )
            if cursor.fetchone()["total"] > 0:
                return jsonify({
                    "error": "No se puede eliminar el comerciante porque tiene puestos asignados"
                }), 400

            cursor.execute(
                "DELETE FROM comerciante WHERE idComerciante = %s",
                (id_comerciante,),
            )
            conn.commit()
        return jsonify({"message": "Comerciante eliminado correctamente"}), 200
    finally:
        conn.close()