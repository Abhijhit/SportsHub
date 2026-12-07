from flask import Blueprint, request, jsonify
from bson import ObjectId
from backend.database import get_db
from backend.services.scoring_service import apply_delivery, create_empty_score, rebuild_score

scoring_bp = Blueprint("scoring", __name__)


def innings_finished(score, overs_limit):
    return score["wickets"] >= 10 or score["legal_balls"] >= overs_limit * 6


def match_result(match, innings):
    first, second = innings
    if second["runs"] >= first["runs"] + 1:
        left = 10 - second["wickets"]
        return {"winner": match["team2"], "message": f'{match["team2"]} won by {left} wickets.'}
    if second["runs"] < first["runs"]:
        diff = first["runs"] - second["runs"]
        return {"winner": match["team1"], "message": f'{match["team1"]} won by {diff} runs.'}
    return {"winner": "Tie", "message": "Match tied."}


def load_match(match_id):
    try: oid = ObjectId(match_id)
    except Exception: return None, None, (jsonify({"error": "Invalid match ID."}), 400)
    db = get_db()
    match = db.matches.find_one({"_id": oid})
    if not match: return db, None, (jsonify({"error": "Match not found."}), 404)
    if not match.get("innings"):
        match["innings"] = [match.get("score") or create_empty_score(), create_empty_score()]
    return db, match, None


@scoring_bp.post("/<match_id>/delivery")
def add_delivery(match_id):
    db, match, error = load_match(match_id)
    if error: return error
    if match.get("status") == "Completed": return jsonify({"error": "Match is already completed."}), 400
    overs_limit = int(match.get("overs_limit", 20))
    innings = match["innings"]
    current = int(match.get("current_innings", 1))
    score = innings[current - 1]
    if innings_finished(score, overs_limit): return jsonify({"error": "This innings has finished."}), 400
    try: apply_delivery(score, request.get_json(silent=True) or {})
    except (ValueError, TypeError) as exc: return jsonify({"error": str(exc)}), 400

    target = match.get("target")
    status = "Live"
    result = None
    if current == 1 and innings_finished(score, overs_limit):
        current = 2
        target = innings[0]["runs"] + 1
    elif current == 2:
        target = innings[0]["runs"] + 1
        if score["runs"] >= target:
            result = match_result(match, innings)
            status = "Completed"
        elif innings_finished(score, overs_limit):
            result = match_result(match, innings)
            status = "Completed"

    active_score = innings[current - 1]
    update = {"innings": innings, "current_innings": current, "score": active_score,
              "target": target, "status": status}
    if result: update["result"] = result
    db.matches.update_one({"_id": match["_id"]}, {"$set": update})
    return jsonify({"message": "Delivery saved successfully.", **update})


@scoring_bp.post("/<match_id>/undo")
def undo_delivery(match_id):
    db, match, error = load_match(match_id)
    if error: return error
    innings = match["innings"]
    current = int(match.get("current_innings", 1))
    if current == 2 and not innings[1].get("history"):
        current = 1
    score = innings[current - 1]
    history = list(score.get("history", []))
    if not history: return jsonify({"error": "Nothing to undo."}), 400
    history.pop()
    innings[current - 1] = rebuild_score(history)
    target = None if current == 1 else innings[0]["runs"] + 1
    update = {"innings": innings, "current_innings": current, "score": innings[current - 1],
              "target": target, "status": "Live" if any(s["history"] for s in innings) else "Scheduled"}
    db.matches.update_one({"_id": match["_id"]}, {"$set": update, "$unset": {"result": ""}})
    return jsonify({"message": "Last delivery undone.", **update, "result": None})
