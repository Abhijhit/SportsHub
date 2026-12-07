from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from backend.database import get_db

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not name or not email or len(password) < 6:
        return jsonify({"error": "Name, valid email and password (minimum 6 characters) are required."}), 400
    db = get_db()
    if db.users.find_one({"email": email}):
        return jsonify({"error": "An account with this email already exists."}), 409
    db.users.insert_one({"name": name, "email": email, "password": generate_password_hash(password)})
    return jsonify({"message": "Registration successful."}), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    user = get_db().users.find_one({"email": email})
    if not user or not check_password_hash(user["password"], password):
        return jsonify({"error": "Incorrect email or password."}), 401
    return jsonify({"message": "Login successful.", "user": {"name": user["name"], "email": user["email"]}})
