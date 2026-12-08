from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from app.config import Config
from app.auth import auth_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    JWTManager(app)
    app.register_blueprint(auth_bp)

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