from functools import wraps
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)
from werkzeug.security import check_password_hash
from app.db import get_db_connection

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def role_required(*roles_permitidos):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            rol = claims.get("rol")
            if rol not in roles_permitidos:
                return jsonify({"error": "Acceso denegado: rol no autorizado"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@auth_bp.post("/login")
def login():
    datos = request.get_json(silent=True) or {}
    username = (datos.get("username") or "").strip()
    password = datos.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Debe enviar username y password"}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idInspector, nombres, apellidos, username, passwordHash, rol
                FROM inspector
                WHERE username = %s
                """,
                (username,),
            )
            inspector = cursor.fetchone()
    finally:
        conn.close()

    if not inspector or not check_password_hash(inspector["passwordHash"], password):
        return jsonify({"error": "Credenciales inválidas"}), 401

    token = create_access_token(
        identity=str(inspector["idInspector"]),
        additional_claims={
            "username": inspector["username"],
            "rol": inspector["rol"],
            "nombre": f"{inspector['nombres']} {inspector['apellidos']}",
        },
    )

    return jsonify({
        "access_token": token,
        "inspector": {
            "idInspector": inspector["idInspector"],
            "username": inspector["username"],
            "rol": inspector["rol"],
            "nombre": f"{inspector['nombres']} {inspector['apellidos']}",
        },
    }), 200


@auth_bp.get("/perfil")
@jwt_required()
def perfil():
    user_id = get_jwt_identity()
    claims = get_jwt()
    return jsonify({
        "idInspector": user_id,
        "username": claims.get("username"),
        "rol": claims.get("rol"),
        "nombre": claims.get("nombre"),
    }), 200