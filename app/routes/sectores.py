import pymysql
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.auth import role_required
from app.db import get_db_connection

sectores_bp = Blueprint("sectores", __name__, url_prefix="/api/sectores")


def _get_json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "El cuerpo debe ser un JSON válido"}), 400)
    return data, None


@sectores_bp.get("")
@jwt_required()
def listar_sectores():
    buscar = (request.args.get("buscar") or "").strip()
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if buscar:
                like = f"%{buscar}%"
                cursor.execute(
                    """
                    SELECT idSector, nombre, descripcion
                    FROM sector
                    WHERE nombre LIKE %s OR descripcion LIKE %s
                    ORDER BY idSector ASC
                    """,
                    (like, like),
                )
            else:
                cursor.execute(
                    """
                    SELECT idSector, nombre, descripcion
                    FROM sector
                    ORDER BY idSector ASC
                    """
                )
            sectores = cursor.fetchall()
        return jsonify({"data": sectores, "total": len(sectores)}), 200
    finally:
        conn.close()


@sectores_bp.get("/<int:id_sector>")
@jwt_required()
def obtener_sector(id_sector):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idSector, nombre, descripcion
                FROM sector
                WHERE idSector = %s
                """,
                (id_sector,),
            )
            sector = cursor.fetchone()
        if not sector:
            return jsonify({"error": "Sector no encontrado"}), 404
        return jsonify({"data": sector}), 200
    finally:
        conn.close()


@sectores_bp.post("")
@role_required("admin")
def crear_sector():
    data, err = _get_json_body()
    if err:
        return err

    nombre = (data.get("nombre") or "").strip()
    descripcion = (data.get("descripcion") or "").strip() or None

    if not nombre:
        return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO sector (nombre, descripcion)
                VALUES (%s, %s)
                """,
                (nombre, descripcion),
            )
            nuevo_id = cursor.lastrowid
            conn.commit()
            cursor.execute(
                """
                SELECT idSector, nombre, descripcion
                FROM sector
                WHERE idSector = %s
                """,
                (nuevo_id,),
            )
            creado = cursor.fetchone()
        return jsonify({"message": "Sector creado correctamente", "data": creado}), 201
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Ya existe un sector con ese nombre"}), 400
    finally:
        conn.close()


@sectores_bp.put("/<int:id_sector>")
@role_required("admin")
def actualizar_sector(id_sector):
    data, err = _get_json_body()
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idSector, nombre, descripcion
                FROM sector
                WHERE idSector = %s
                """,
                (id_sector,),
            )
            actual = cursor.fetchone()
            if not actual:
                return jsonify({"error": "Sector no encontrado"}), 404

            nombre = (
                (data["nombre"] or "").strip()
                if "nombre" in data and data["nombre"] is not None
                else actual["nombre"]
            )
            if not nombre:
                return jsonify({"error": "El campo 'nombre' no puede estar vacío"}), 400

            descripcion = (
                (data["descripcion"] or "").strip() or None
                if "descripcion" in data
                else actual["descripcion"]
            )

            cursor.execute(
                """
                UPDATE sector
                SET nombre = %s, descripcion = %s
                WHERE idSector = %s
                """,
                (nombre, descripcion, id_sector),
            )
            conn.commit()
            cursor.execute(
                """
                SELECT idSector, nombre, descripcion
                FROM sector
                WHERE idSector = %s
                """,
                (id_sector,),
            )
            actualizado = cursor.fetchone()
        return jsonify({"message": "Sector actualizado correctamente", "data": actualizado}), 200
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Ya existe un sector con ese nombre"}), 400
    finally:
        conn.close()


@sectores_bp.delete("/<int:id_sector>")
@role_required("admin")
def eliminar_sector(id_sector):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT idSector FROM sector WHERE idSector = %s", (id_sector,))
            if not cursor.fetchone():
                return jsonify({"error": "Sector no encontrado"}), 404

            cursor.execute(
                "SELECT COUNT(*) AS total FROM puesto WHERE idSector = %s",
                (id_sector,),
            )
            if cursor.fetchone()["total"] > 0:
                return jsonify({
                    "error": "No se puede eliminar el sector porque tiene puestos asociados"
                }), 400

            cursor.execute("DELETE FROM sector WHERE idSector = %s", (id_sector,))
            conn.commit()
        return jsonify({"message": "Sector eliminado correctamente"}), 200
    finally:
        conn.close()