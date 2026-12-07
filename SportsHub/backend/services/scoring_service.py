def create_empty_score():
    return {
        "runs": 0, "wickets": 0, "legal_balls": 0,
        "overs": "0.0", "run_rate": 0.0,
        "extras": {"wides": 0, "no_balls": 0, "byes": 0, "leg_byes": 0},
        "history": []
    }


def apply_delivery(score, event):
    kind = str(event.get("type", "RUNS")).upper()
    runs = int(event.get("runs", 0) or 0)
    if runs < 0:
        raise ValueError("Runs cannot be negative.")
    if score.get("wickets", 0) >= 10:
        raise ValueError("All wickets have fallen.")
    if kind == "RUNS" and runs not in (0, 1, 2, 3, 4, 6):
        raise ValueError("Choose 0, 1, 2, 3, 4 or 6 runs.")
    if kind not in ("RUNS", "WD", "NB", "B", "LB", "W"):
        raise ValueError("Unsupported scoring event.")

    # Store the original event so Undo can rebuild every total accurately.
    label = ""
    if kind == "RUNS":
        score["runs"] += runs
        score["legal_balls"] += 1
        label = str(runs)
    elif kind == "WD":
        extra = max(1, runs)
        score["runs"] += extra
        score["extras"]["wides"] += extra
        label = f"WD +{extra}"
    elif kind == "NB":
        extra = max(1, runs)
        score["runs"] += extra
        score["extras"]["no_balls"] += extra
        label = f"NB +{extra}"
    elif kind == "B":
        score["runs"] += runs
        score["extras"]["byes"] += runs
        score["legal_balls"] += 1
        label = f"B {runs}"
    elif kind == "LB":
        score["runs"] += runs
        score["extras"]["leg_byes"] += runs
        score["legal_balls"] += 1
        label = f"LB {runs}"
    elif kind == "W":
        score["wickets"] += 1
        score["legal_balls"] += 1
        label = "W"

    score.setdefault("history", []).append(label)
    balls = score["legal_balls"]
    score["overs"] = f"{balls // 6}.{balls % 6}"
    score["run_rate"] = round(score["runs"] / (balls / 6), 2) if balls else 0.0
    return score


def rebuild_score(labels):
    score = create_empty_score()
    for label in labels:
        if label == "W": event = {"type": "W"}
        elif label.startswith("WD +"): event = {"type": "WD", "runs": int(label.split("+")[1])}
        elif label.startswith("NB +"): event = {"type": "NB", "runs": int(label.split("+")[1])}
        elif label.startswith("B "): event = {"type": "B", "runs": int(label.split()[1])}
        elif label.startswith("LB "): event = {"type": "LB", "runs": int(label.split()[1])}
        else: event = {"type": "RUNS", "runs": int(label)}
        apply_delivery(score, event)
    return score
