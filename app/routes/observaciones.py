from datetime import date
import pymysql
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.auth import role_required
from app.db import get_db_connection

observaciones_bp = Blueprint(
    "observaciones", __name__, url_prefix="/api/observaciones"
)

GRAVEDADES_VALIDAS = {"leve", "moderada", "grave", "critica"}
ESTADOS_VALIDOS = {"pendiente", "en_proceso", "corregida", "vencida"}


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


def _serializar_observacion(row):
    if not row:
        return None
    item = dict(row)
    for campo in ("fechaLimite", "fechaCorreccion"):
        if item.get(campo) is not None:
            item[campo] = str(item[campo])
    return item


def _recalcular_estado_inspeccion(cursor, id_inspeccion):
    cursor.execute(
        """
        SELECT estado
        FROM inspeccion
        WHERE idInspeccion = %s
        """,
        (id_inspeccion,),
    )
    insp = cursor.fetchone()
    if not insp or insp["estado"] == "cerrada":
        return

    cursor.execute(
        """
        SELECT COUNT(*) AS pendientes
        FROM observacion
        WHERE idInspeccion = %s AND LOWER(estado) != 'corregida'
        """,
        (id_inspeccion,),
    )
    pendientes = cursor.fetchone()["pendientes"]
    nuevo_estado = "observada" if pendientes > 0 else "aprobada"
    cursor.execute(
        """
        UPDATE inspeccion
        SET estado = %s
        WHERE idInspeccion = %s
        """,
        (nuevo_estado, id_inspeccion),
    )


@observaciones_bp.get("")
@jwt_required()
def listar_observaciones():
    estado = (request.args.get("estado") or "").strip().lower()
    gravedad = (request.args.get("gravedad") or "").strip().lower()
    id_inspeccion = request.args.get("idInspeccion")

    filtros = []
    params = []

    if estado:
        filtros.append("LOWER(o.estado) = %s")
        params.append(estado)

    if gravedad:
        filtros.append("LOWER(o.gravedad) = %s")
        params.append(gravedad)

    if id_inspeccion:
        parsed_insp, err = _parse_int(id_inspeccion, "idInspeccion")
        if err:
            return err
        filtros.append("o.idInspeccion = %s")
        params.append(parsed_insp)

    where_sql = f"WHERE {' AND '.join(filtros)}" if filtros else ""

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT
                    o.idObservacion,
                    o.descripcion,
                    o.gravedad,
                    o.estado,
                    o.tipoSancion,
                    o.fechaLimite,
                    o.fechaCorreccion,
                    o.detalleCorreccion,
                    o.idInspeccion,
                    o.idInspeccionVerificacion,
                    i.motivo AS inspeccionMotivo,
                    p.numeroPuesto
                FROM observacion o
                INNER JOIN inspeccion i ON o.idInspeccion = i.idInspeccion
                INNER JOIN puesto p ON i.idPuesto = p.idPuesto
                {where_sql}
                ORDER BY o.idObservacion DESC
                """,
                tuple(params),
            )
            filas = cursor.fetchall()
        data = [_serializar_observacion(f) for f in filas]
        return jsonify({"data": data, "total": len(data)}), 200
    finally:
        conn.close()


@observaciones_bp.get("/<int:id_observacion>")
@jwt_required()
def obtener_observacion(id_observacion):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    o.idObservacion,
                    o.descripcion,
                    o.gravedad,
                    o.estado,
                    o.tipoSancion,
                    o.fechaLimite,
                    o.fechaCorreccion,
                    o.detalleCorreccion,
                    o.idInspeccion,
                    o.idInspeccionVerificacion,
                    i.motivo AS inspeccionMotivo,
                    p.numeroPuesto
                FROM observacion o
                INNER JOIN inspeccion i ON o.idInspeccion = i.idInspeccion
                INNER JOIN puesto p ON i.idPuesto = p.idPuesto
                WHERE o.idObservacion = %s
                """,
                (id_observacion,),
            )
            obs = cursor.fetchone()
        if not obs:
            return jsonify({"error": "Observación no encontrada"}), 404
        return jsonify({"data": _serializar_observacion(obs)}), 200
    finally:
        conn.close()


@observaciones_bp.post("")
@role_required("admin", "inspector")
def crear_observacion():
    data, err = _get_json_body()
    if err:
        return err

    descripcion = (data.get("descripcion") or "").strip()
    gravedad = (data.get("gravedad") or "moderada").strip().lower()
    estado = (data.get("estado") or "pendiente").strip().lower()
    tipo_sancion = (data.get("tipoSancion") or "").strip() or None
    fecha_limite = (data.get("fechaLimite") or "").strip()

    if not descripcion or not fecha_limite or "idInspeccion" not in data:
        return jsonify({
            "error": "Los campos 'descripcion', 'fechaLimite' e 'idInspeccion' son obligatorios"
        }), 400

    if gravedad not in GRAVEDADES_VALIDAS:
        return jsonify({
            "error": f"Gravedad inválida. Permitidas: {', '.join(sorted(GRAVEDADES_VALIDAS))}"
        }), 400

    if estado not in ESTADOS_VALIDOS:
        return jsonify({
            "error": f"Estado inválido. Permitidos: {', '.join(sorted(ESTADOS_VALIDOS))}"
        }), 400

    id_inspeccion, err = _parse_int(data.get("idInspeccion"), "idInspeccion")
    if err:
        return err

    id_insp_verif = None
    if data.get("idInspeccionVerificacion") is not None:
        id_insp_verif, err = _parse_int(
            data.get("idInspeccionVerificacion"), "idInspeccionVerificacion"
        )
        if err:
            return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT idInspeccion FROM inspeccion WHERE idInspeccion = %s",
                (id_inspeccion,),
            )
            if not cursor.fetchone():
                return jsonify({"error": "La inspección especificada no existe"}), 400

            if id_insp_verif is not None:
                cursor.execute(
                    "SELECT idInspeccion FROM inspeccion WHERE idInspeccion = %s",
                    (id_insp_verif,),
                )
                if not cursor.fetchone():
                    return jsonify({
                        "error": "La inspección de verificación especificada no existe"
                    }), 400

            cursor.execute(
                """
                INSERT INTO observacion (
                    descripcion, gravedad, estado, tipoSancion, fechaLimite,
                    idInspeccion, idInspeccionVerificacion
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    descripcion,
                    gravedad,
                    estado,
                    tipo_sancion,
                    fecha_limite,
                    id_inspeccion,
                    id_insp_verif,
                ),
            )
            nuevo_id = cursor.lastrowid
            _recalcular_estado_inspeccion(cursor, id_inspeccion)
            conn.commit()

            cursor.execute(
                """
                SELECT
                    idObservacion, descripcion, gravedad, estado, tipoSancion,
                    fechaLimite, fechaCorreccion, detalleCorreccion,
                    idInspeccion, idInspeccionVerificacion
                FROM observacion
                WHERE idObservacion = %s
                """,
                (nuevo_id,),
            )
            creada = cursor.fetchone()
        return jsonify({
            "message": "Observación registrada correctamente",
            "data": _serializar_observacion(creada),
        }), 201
    except pymysql.IntegrityError as exc:
        conn.rollback()
        return jsonify({"error": f"Error de integridad o formato en los datos: {exc}"}), 400
    finally:
        conn.close()


@observaciones_bp.put("/<int:id_observacion>")
@role_required("admin", "inspector")
def actualizar_observacion(id_observacion):
    data, err = _get_json_body()
    if err:
        return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    idObservacion, descripcion, gravedad, estado, tipoSancion,
                    fechaLimite, fechaCorreccion, detalleCorreccion,
                    idInspeccion, idInspeccionVerificacion
                FROM observacion
                WHERE idObservacion = %s
                """,
                (id_observacion,),
            )
            actual = cursor.fetchone()
            if not actual:
                return jsonify({"error": "Observación no encontrada"}), 404

            descripcion = (
                (data["descripcion"] or "").strip()
                if "descripcion" in data and data["descripcion"] is not None
                else actual["descripcion"]
            )
            if not descripcion:
                return jsonify({"error": "El campo 'descripcion' no puede estar vacío"}), 400

            gravedad = (
                (data["gravedad"] or "").strip().lower()
                if "gravedad" in data and data["gravedad"] is not None
                else actual["gravedad"]
            )
            if gravedad not in GRAVEDADES_VALIDAS:
                return jsonify({
                    "error": f"Gravedad inválida. Permitidas: {', '.join(sorted(GRAVEDADES_VALIDAS))}"
                }), 400

            estado = (
                (data["estado"] or "").strip().lower()
                if "estado" in data and data["estado"] is not None
                else actual["estado"]
            )
            if estado not in ESTADOS_VALIDOS:
                return jsonify({
                    "error": f"Estado inválido. Permitidos: {', '.join(sorted(ESTADOS_VALIDOS))}"
                }), 400

            tipo_sancion = (
                (data["tipoSancion"] or "").strip() or None
                if "tipoSancion" in data
                else actual["tipoSancion"]
            )
            fecha_limite = (
                str(data["fechaLimite"]).strip()
                if "fechaLimite" in data and data["fechaLimite"] is not None
                else str(actual["fechaLimite"])
            )
            fecha_correccion = (
                str(data["fechaCorreccion"]).strip() or None
                if "fechaCorreccion" in data
                else (str(actual["fechaCorreccion"]) if actual["fechaCorreccion"] else None)
            )
            detalle_correccion = (
                (data["detalleCorreccion"] or "").strip() or None
                if "detalleCorreccion" in data
                else actual["detalleCorreccion"]
            )

            id_insp_verif = actual["idInspeccionVerificacion"]
            if "idInspeccionVerificacion" in data:
                if data["idInspeccionVerificacion"] is None:
                    id_insp_verif = None
                else:
                    id_insp_verif, err = _parse_int(
                        data["idInspeccionVerificacion"], "idInspeccionVerificacion"
                    )
                    if err:
                        return err
                    cursor.execute(
                        "SELECT idInspeccion FROM inspeccion WHERE idInspeccion = %s",
                        (id_insp_verif,),
                    )
                    if not cursor.fetchone():
                        return jsonify({
                            "error": "La inspección de verificación especificada no existe"
                        }), 400

            cursor.execute(
                """
                UPDATE observacion
                SET descripcion = %s,
                    gravedad = %s,
                    estado = %s,
                    tipoSancion = %s,
                    fechaLimite = %s,
                    fechaCorreccion = %s,
                    detalleCorreccion = %s,
                    idInspeccionVerificacion = %s
                WHERE idObservacion = %s
                """,
                (
                    descripcion,
                    gravedad,
                    estado,
                    tipo_sancion,
                    fecha_limite,
                    fecha_correccion,
                    detalle_correccion,
                    id_insp_verif,
                    id_observacion,
                ),
            )
            _recalcular_estado_inspeccion(cursor, actual["idInspeccion"])
            conn.commit()

            cursor.execute(
                """
                SELECT
                    idObservacion, descripcion, gravedad, estado, tipoSancion,
                    fechaLimite, fechaCorreccion, detalleCorreccion,
                    idInspeccion, idInspeccionVerificacion
                FROM observacion
                WHERE idObservacion = %s
                """,
                (id_observacion,),
            )
            actualizada = cursor.fetchone()
        return jsonify({
            "message": "Observación actualizada correctamente",
            "data": _serializar_observacion(actualizada),
        }), 200
    except pymysql.IntegrityError as exc:
        conn.rollback()
        return jsonify({"error": f"Error de integridad o formato en los datos: {exc}"}), 400
    finally:
        conn.close()


@observaciones_bp.patch("/<int:id_observacion>/corregir")
@role_required("admin", "inspector")
def registrar_correccion(id_observacion):
    data, err = _get_json_body()
    if err:
        return err

    detalle_correccion = (data.get("detalleCorreccion") or "").strip()
    if not detalle_correccion:
        return jsonify({
            "error": "El campo 'detalleCorreccion' es obligatorio para registrar la corrección"
        }), 400

    fecha_correccion = (data.get("fechaCorreccion") or "").strip() or date.today().isoformat()

    id_insp_verif = None
    if data.get("idInspeccionVerificacion") is not None:
        id_insp_verif, err = _parse_int(
            data.get("idInspeccionVerificacion"), "idInspeccionVerificacion"
        )
        if err:
            return err

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT idObservacion, idInspeccion, idInspeccionVerificacion
                FROM observacion
                WHERE idObservacion = %s
                """,
                (id_observacion,),
            )
            actual = cursor.fetchone()
            if not actual:
                return jsonify({"error": "Observación no encontrada"}), 404

            verif_final = (
                id_insp_verif
                if id_insp_verif is not None
                else actual["idInspeccionVerificacion"]
            )
            if verif_final is not None:
                cursor.execute(
                    "SELECT idInspeccion FROM inspeccion WHERE idInspeccion = %s",
                    (verif_final,),
                )
                if not cursor.fetchone():
                    return jsonify({
                        "error": "La inspección de verificación especificada no existe"
                    }), 400

            cursor.execute(
                """
                UPDATE observacion
                SET estado = 'corregida',
                    fechaCorreccion = %s,
                    detalleCorreccion = %s,
                    idInspeccionVerificacion = %s
                WHERE idObservacion = %s
                """,
                (
                    fecha_correccion,
                    detalle_correccion,
                    verif_final,
                    id_observacion,
                ),
            )
            _recalcular_estado_inspeccion(cursor, actual["idInspeccion"])
            conn.commit()

            cursor.execute(
                """
                SELECT
                    idObservacion, descripcion, gravedad, estado, tipoSancion,
                    fechaLimite, fechaCorreccion, detalleCorreccion,
                    idInspeccion, idInspeccionVerificacion
                FROM observacion
                WHERE idObservacion = %s
                """,
                (id_observacion,),
            )
            corregida = cursor.fetchone()
        return jsonify({
            "message": "Corrección registrada correctamente",
            "data": _serializar_observacion(corregida),
        }), 200
    except pymysql.IntegrityError as exc:
        conn.rollback()
        return jsonify({"error": f"Error de integridad o formato en los datos: {exc}"}), 400
    finally:
        conn.close()


@observaciones_bp.delete("/<int:id_observacion>")
@role_required("admin", "inspector")
def eliminar_observacion(id_observacion):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT idObservacion, idInspeccion FROM observacion WHERE idObservacion = %s",
                (id_observacion,),
            )
            obs = cursor.fetchone()
            if not obs:
                return jsonify({"error": "Observación no encontrada"}), 404

            cursor.execute(
                "DELETE FROM observacion WHERE idObservacion = %s",
                (id_observacion,),
            )
            _recalcular_estado_inspeccion(cursor, obs["idInspeccion"])
            conn.commit()
        return jsonify({"message": "Observación eliminada correctamente"}), 200
    finally:
        conn.close()