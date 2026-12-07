from flask import Blueprint, request, jsonify
from bson import ObjectId
from backend.database import get_db
from backend.services.scoring_service import create_empty_score

matches_bp = Blueprint("matches", __name__)


def serialize(m):
    innings = m.get("innings") or [m.get("score") or create_empty_score(), create_empty_score()]
    return {
        "id": str(m["_id"]), "team1_id": m["team1_id"], "team2_id": m["team2_id"],
        "team1": m["team1"], "team2": m["team2"], "date": m.get("date", ""),
        "venue": m.get("venue", ""), "overs_limit": int(m.get("overs_limit", 20)),
        "status": m.get("status", "Scheduled"), "score": m.get("score", innings[0]),
        "innings": innings, "current_innings": m.get("current_innings", 1),
        "target": m.get("target"), "result": m.get("result")
    }


@matches_bp.get("")
def list_matches():
    return jsonify([serialize(m) for m in get_db().matches.find().sort("_id", -1)])


@matches_bp.post("")
def add_match():
    data = request.get_json(silent=True) or {}
    db = get_db()
    try:
        t1 = db.teams.find_one({"_id": ObjectId(str(data.get("team1_id", "")))})
        t2 = db.teams.find_one({"_id": ObjectId(str(data.get("team2_id", "")))})
        overs = int(data.get("overs_limit", 20))
    except (Exception, ValueError):
        t1 = t2 = None
        overs = 0
    if not t1 or not t2 or t1["_id"] == t2["_id"]:
        return jsonify({"error": "Choose two different registered teams."}), 400
    if not 1 <= overs <= 50:
        return jsonify({"error": "Overs must be between 1 and 50."}), 400
    doc = {
        "team1_id": str(t1["_id"]), "team2_id": str(t2["_id"]),
        "team1": t1["name"], "team2": t2["name"],
        "date": str(data.get("date", "")), "venue": str(data.get("venue", "")).strip(),
        "overs_limit": overs, "status": "Scheduled",
        "innings": [create_empty_score(), create_empty_score()],
        "current_innings": 1, "score": create_empty_score(), "target": None, "result": None
    }
    result = db.matches.insert_one(doc)
    return jsonify({"id": str(result.inserted_id), "message": "Match created."}), 201


@matches_bp.delete("/<match_id>")
def delete_match(match_id):
    try: oid = ObjectId(match_id)
    except Exception: return jsonify({"error": "Invalid match ID."}), 400
    result = get_db().matches.delete_one({"_id": oid})
    if not result.deleted_count: return jsonify({"error": "Match not found."}), 404
    return jsonify({"message": "Match deleted."})
