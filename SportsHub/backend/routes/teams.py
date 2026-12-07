from flask import Blueprint, request, jsonify
from bson import ObjectId
from backend.database import get_db

teams_bp = Blueprint("teams", __name__)

def serialize(doc):
    return {"id": str(doc["_id"]), "name": doc["name"], "captain": doc.get("captain", ""), "city": doc.get("city", "")}

@teams_bp.get("")
def list_teams():
    return jsonify([serialize(x) for x in get_db().teams.find().sort("name", 1)])

@teams_bp.post("")
def add_team():
    data = request.get_json(silent=True) or {}
    name, captain, city = [str(data.get(k, "")).strip() for k in ("name", "captain", "city")]
    if not all((name, captain, city)):
        return jsonify({"error": "Team name, captain and city are required."}), 400
    db = get_db()
    if db.teams.find_one({"name": {"$regex": f"^{name}$", "$options": "i"}}):
        return jsonify({"error": "This team already exists."}), 409
    result = db.teams.insert_one({"name": name, "captain": captain, "city": city})
    return jsonify({"id": str(result.inserted_id), "message": "Team added."}), 201

@teams_bp.put("/<team_id>")
def update_team(team_id):
    data = request.get_json(silent=True) or {}
    try: oid = ObjectId(team_id)
    except Exception: return jsonify({"error": "Invalid team ID."}), 400
    fields = {k: str(data.get(k, "")).strip() for k in ("name", "captain", "city")}
    if not all(fields.values()): return jsonify({"error": "All team fields are required."}), 400
    result = get_db().teams.update_one({"_id": oid}, {"$set": fields})
    if not result.matched_count: return jsonify({"error": "Team not found."}), 404
    return jsonify({"message": "Team updated."})

@teams_bp.delete("/<team_id>")
def delete_team(team_id):
    try: oid = ObjectId(team_id)
    except Exception: return jsonify({"error": "Invalid team ID."}), 400
    db = get_db()
    result = db.teams.delete_one({"_id": oid})
    if not result.deleted_count: return jsonify({"error": "Team not found."}), 404
    db.players.delete_many({"team_id": team_id})
    return jsonify({"message": "Team deleted."})
