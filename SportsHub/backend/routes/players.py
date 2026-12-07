from flask import Blueprint, request, jsonify
from bson import ObjectId
from backend.database import get_db

players_bp = Blueprint("players", __name__)

def serialize(p):
    return {"id": str(p["_id"]), "name": p["name"], "age": p.get("age", ""), "role": p.get("role", ""), "team_id": p.get("team_id", ""), "team_name": p.get("team_name", "")}

@players_bp.get("")
def list_players():
    return jsonify([serialize(p) for p in get_db().players.find().sort("name", 1)])

@players_bp.post("")
def add_player():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    role = str(data.get("role", "")).strip()
    team_id = str(data.get("team_id", "")).strip()
    age = data.get("age", "")
    if not name or not role or not team_id: return jsonify({"error": "Name, role and team are required."}), 400
    db = get_db()
    try: team = db.teams.find_one({"_id": ObjectId(team_id)})
    except Exception: team = None
    if not team: return jsonify({"error": "Select a valid team."}), 400
    result = db.players.insert_one({"name": name, "age": age, "role": role, "team_id": team_id, "team_name": team["name"]})
    return jsonify({"id": str(result.inserted_id), "message": "Player added."}), 201

@players_bp.put("/<player_id>")
def update_player(player_id):
    data = request.get_json(silent=True) or {}
    try: oid = ObjectId(player_id)
    except Exception: return jsonify({"error": "Invalid player ID."}), 400
    fields = {k: data.get(k, "") for k in ("name", "age", "role")}
    if not str(fields["name"]).strip() or not str(fields["role"]).strip(): return jsonify({"error": "Name and role are required."}), 400
    result = get_db().players.update_one({"_id": oid}, {"$set": fields})
    if not result.matched_count: return jsonify({"error": "Player not found."}), 404
    return jsonify({"message": "Player updated."})

@players_bp.delete("/<player_id>")
def delete_player(player_id):
    try: oid = ObjectId(player_id)
    except Exception: return jsonify({"error": "Invalid player ID."}), 400
    result = get_db().players.delete_one({"_id": oid})
    if not result.deleted_count: return jsonify({"error": "Player not found."}), 404
    return jsonify({"message": "Player deleted."})
