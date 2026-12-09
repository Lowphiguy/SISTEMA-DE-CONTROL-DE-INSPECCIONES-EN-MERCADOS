
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.config import Config
from app.auth import auth_bp
from app.routes.sectores import sectores_bp
from app.routes.comerciantes import comerciantes_bp
from app.routes.puestos import puestos_bp
from app.routes.inspectores import inspectores_bp
from app.routes.inspecciones import inspecciones_bp
from app.routes.observaciones import observaciones_bp
from app.routes.reportes import reportes_bp


def create_app():
    
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    JWTManager(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(sectores_bp)
    app.register_blueprint(comerciantes_bp)
    app.register_blueprint(puestos_bp)
    app.register_blueprint(inspectores_bp)
    app.register_blueprint(inspecciones_bp)
    app.register_blueprint(observaciones_bp)
    app.register_blueprint(reportes_bp)

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "mensaje": "Servidor Flask y JWT activos"
        }), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)