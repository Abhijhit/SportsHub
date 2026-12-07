import os
from flask import Flask, send_from_directory, jsonify
from dotenv import load_dotenv
from backend.routes.auth import auth_bp
from backend.routes.teams import teams_bp
from backend.routes.players import players_bp
from backend.routes.matches import matches_bp
from backend.routes.scoring import scoring_bp

load_dotenv()
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="/static")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "development-secret-change-me")

@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.get("/pages/<path:filename>")
def pages(filename):
    return send_from_directory(os.path.join(FRONTEND_DIR, "pages"), filename)

@app.get("/health")
def health():
    try:
        from backend.database import get_db
        get_db().command("ping")
        return jsonify({"status": "ok", "database": "connected"})
    except Exception as exc:
        return jsonify({"status": "error", "database": "not connected", "detail": str(exc)}), 503

app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(teams_bp, url_prefix="/api/teams")
app.register_blueprint(players_bp, url_prefix="/api/players")
app.register_blueprint(matches_bp, url_prefix="/api/matches")
app.register_blueprint(scoring_bp, url_prefix="/api/scoring")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
