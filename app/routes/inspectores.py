import pymysql
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash
from app.auth import role_required
from app.db import get_db_connection

inspectores_bp = Blueprint("inspectores", __name__, url_prefix="/api/inspectores")

ROLES_VALIDOS = {"admin", "inspector"}

CAMPOS_PUBLICOS = """
    idInspector, nombres, apellidos, ci, telefono, username, rol
"""


def _get_json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "El cuerpo debe ser un JSON válido"}), 400)
    return data, None


@inspectores_bp.get("")
@role_required("admin")
def listar_inspectores():
    rol = (request.args.get("rol") or "").strip().lower()
    buscar = (request.args.get("buscar") or "").strip()

    filtros = []
    params = []

    if rol:
        filtros.append("LOWER(rol) = %s")
        params.append(rol)

    if buscar:
        like = f"%{buscar}%"
        filtros.append(
            "(nombres LIKE %s OR apellidos LIKE %s OR ci LIKE %s OR username LIKE %s)"
        )
        params.extend([like, like, like, like])

    where_sql = f"WHERE {' AND '.join(filtros)}" if filtros else ""

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT {CAMPOS_PUBLICOS}
                FROM inspector
                {where_sql}
                ORDER BY idInspector ASC
                """,
                tuple(params),
            )
            inspectores = cursor.fetchall()
        return jsonify({"data": inspectores, "total": len(inspectores)}), 200
    finally:
        conn.close()


@inspectores_bp.get("/<int:id_inspector>")
@role_required("admin")
def obtener_inspector(id_inspector):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT {CAMPOS_PUBLICOS}
                FROM inspector
                WHERE idInspector = %s
                """,
                (id_inspector,),
            )
            inspector = cursor.fetchone()
        if not inspector:
            return jsonify({"error": "Inspector no encontrado"}), 404
        return jsonify({"data": inspector}), 200
    finally:
        conn.close()


@inspectores_bp.post("")
@role_required("admin")
def crear_inspector():
    data, err = _get_json_body()
    if err:
        return err

    nombres = (data.get("nombres") or "").strip()
    apellidos = (data.get("apellidos") or "").strip()
    ci = (data.get("ci") or "").strip()
    telefono = (data.get("telefono") or "").strip() or None
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    rol = (data.get("rol") or "inspector").strip().lower()

    if not nombres or not apellidos or not ci or not username or not password:
        return jsonify({
            "error": "Los campos 'nombres', 'apellidos', 'ci', 'username' y 'password' son obligatorios"
        }), 400

    if len(password) < 6:
        return jsonify({"error": "La contraseña debe tener al menos 6 caracteres"}), 400

    if rol not in ROLES_VALIDOS:
        return jsonify({
            "error": f"Rol inválido. Roles permitidos: {', '.join(sorted(ROLES_VALIDOS))}"
        }), 400

    password_hash = generate_password_hash(password)

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO inspector (nombres, apellidos, ci, telefono, username, passwordHash, rol)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (nombres, apellidos, ci, telefono, username, password_hash, rol),
            )
            nuevo_id = cursor.lastrowid
            conn.commit()
            cursor.execute(
                f"""
                SELECT {CAMPOS_PUBLICOS}
                FROM inspector
                WHERE idInspector = %s
                """,
                (nuevo_id,),
            )
            creado = cursor.fetchone()
        return jsonify({"message": "Inspector creado correctamente", "data": creado}), 201
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Ya existe un inspector con ese CI o username"}), 400
    finally:
        conn.close()


@inspectores_bp.put("/<int:id_inspector>")
@role_required("admin")
def actualizar_inspector(id_inspector):
    data, err = _get_json_body()
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT {CAMPOS_PUBLICOS}
                FROM inspector
                WHERE idInspector = %s
                """,
                (id_inspector,),
            )
            actual = cursor.fetchone()
            if not actual:
                return jsonify({"error": "Inspector no encontrado"}), 404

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
            username = (
                (data["username"] or "").strip()
                if "username" in data and data["username"] is not None
                else actual["username"]
            )
            rol = (
                (data["rol"] or "").strip().lower()
                if "rol" in data and data["rol"] is not None
                else actual["rol"]
            )

            if not nombres or not apellidos or not ci or not username:
                return jsonify({
                    "error": "'nombres', 'apellidos', 'ci' y 'username' no pueden estar vacíos"
                }), 400

            if rol not in ROLES_VALIDOS:
                return jsonify({
                    "error": f"Rol inválido. Roles permitidos: {', '.join(sorted(ROLES_VALIDOS))}"
                }), 400

            sets = [
                "nombres = %s",
                "apellidos = %s",
                "ci = %s",
                "telefono = %s",
                "username = %s",
                "rol = %s",
            ]
            params = [nombres, apellidos, ci, telefono, username, rol]

            if "password" in data and data["password"]:
                if len(data["password"]) < 6:
                    return jsonify({"error": "La contraseña debe tener al menos 6 caracteres"}), 400
                sets.append("passwordHash = %s")
                params.append(generate_password_hash(data["password"]))

            params.append(id_inspector)

            cursor.execute(
                f"""
                UPDATE inspector
                SET {', '.join(sets)}
                WHERE idInspector = %s
                """,
                tuple(params),
            )
            conn.commit()
            cursor.execute(
                f"""
                SELECT {CAMPOS_PUBLICOS}
                FROM inspector
                WHERE idInspector = %s
                """,
                (id_inspector,),
            )
            actualizado = cursor.fetchone()
        return jsonify({"message": "Inspector actualizado correctamente", "data": actualizado}), 200
    except pymysql.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Ya existe un inspector con ese CI o username"}), 400
    finally:
        conn.close()


@inspectores_bp.delete("/<int:id_inspector>")
@role_required("admin")
def eliminar_inspector(id_inspector):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT idInspector FROM inspector WHERE idInspector = %s",
                (id_inspector,),
            )
            if not cursor.fetchone():
                return jsonify({"error": "Inspector no encontrado"}), 404

            cursor.execute(
                "SELECT COUNT(*) AS total FROM inspeccion WHERE idInspector = %s",
                (id_inspector,),
            )
            if cursor.fetchone()["total"] > 0:
                return jsonify({
                    "error": "No se puede eliminar el inspector porque tiene inspecciones asignadas"
                }), 400

            cursor.execute(
                "DELETE FROM inspector WHERE idInspector = %s",
                (id_inspector,),
            )
            conn.commit()
        return jsonify({"message": "Inspector eliminado correctamente"}), 200
    finally:
        conn.close()