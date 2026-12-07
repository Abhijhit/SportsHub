const matchId = new URLSearchParams(location.search).get("match");
let currentMatch = null;
let saving = false;
const emptyScore = () => ({runs:0,wickets:0,legal_balls:0,overs:"0.0",run_rate:0,extras:{},history:[]});
function render() {
    const inn = currentMatch.innings || [currentMatch.score || emptyScore(), emptyScore()];
    const n = currentMatch.current_innings || 1;
    const a = inn[0] || emptyScore(), b = inn[1] || emptyScore();
    const score = inn[n - 1] || emptyScore();
    document.getElementById("matchTitle").innerHTML = `<h2>${escapeHtml(currentMatch.team1)} vs ${escapeHtml(currentMatch.team2)}</h2><p class="muted">${escapeHtml(currentMatch.date || "")} · ${escapeHtml(currentMatch.venue || "")} · ${currentMatch.overs_limit || 20} overs per innings</p>`;
    document.getElementById("inningsSummary").innerHTML = `<div class="notice"><h3>${escapeHtml(currentMatch.team1)} ${n===1?"(Batting)":""}</h3><strong>${a.runs}/${a.wickets}</strong><p>${a.overs} overs</p></div><div class="notice"><h3>${escapeHtml(currentMatch.team2)} ${n===2?"(Batting)":""}</h3><strong>${b.runs}/${b.wickets}</strong><p>${b.overs} overs</p></div>`;
    const batting = n === 1 ? currentMatch.team1 : currentMatch.team2;
    document.getElementById("inningsLabel").textContent = `${batting} — ${n === 1 ? "First" : "Second"} Innings`;
    document.getElementById("score").textContent = `${score.runs}/${score.wickets}`;
    document.getElementById("overs").textContent = `Overs: ${score.overs} / ${currentMatch.overs_limit || 20}`;
    document.getElementById("rate").textContent = `Run rate: ${Number(score.run_rate || 0).toFixed(2)}`;
    const ex = score.extras || {}; const total = (ex.wides||0)+(ex.no_balls||0)+(ex.byes||0)+(ex.leg_byes||0);
    document.getElementById("extras").textContent = `Extras: ${total} (WD ${ex.wides||0}, NB ${ex.no_balls||0}, B ${ex.byes||0}, LB ${ex.leg_byes||0})`;
    document.getElementById("targetInfo").textContent = n === 2 ? `Target: ${currentMatch.target || a.runs+1} · Need ${Math.max(0,(currentMatch.target || a.runs+1)-b.runs)} runs` : "First innings — set the total for the chase";
    document.getElementById("history").textContent = (score.history || []).join(" · ") || "No deliveries recorded yet.";
    document.getElementById("resultBox").innerHTML = currentMatch.result ? `<div class="notice"><h2>Match Completed</h2><h3>${escapeHtml(currentMatch.result.message)}</h3></div>` : "";
    const disabled = currentMatch.status === "Completed" || saving;
    document.querySelectorAll(".score-buttons button, #undo").forEach(btn => btn.disabled = disabled);
}
async function load() {
    if (!matchId) { showMessage("No match selected. Open this page from Matches.", true); return; }
    const list = await api("/matches"); currentMatch = list.find(m => m.id === matchId);
    if (!currentMatch) { showMessage("Match not found.", true); return; }
    render();
}
async function sendScoring(path, body) {
    if (saving || !currentMatch || currentMatch.status === "Completed") return;
    saving = true; render();
    try {
        const data = await api(path, {method:"POST", body:JSON.stringify(body)});
        currentMatch.innings = data.innings; currentMatch.current_innings = data.current_innings;
        currentMatch.score = data.score; currentMatch.target = data.target;
        currentMatch.status = data.status; currentMatch.result = data.result || null;
        showMessage(data.message || "Score updated.");
    } catch (err) { showMessage(err.message, true); }
    finally { saving = false; render(); }
}
document.querySelector(".score-buttons").addEventListener("click", e => {
    const btn = e.target.closest("button"); if (!btn) return;
    sendScoring(`/scoring/${matchId}/delivery`, {type:btn.dataset.type, runs:Number(btn.dataset.runs || 0)});
});
document.getElementById("undo").addEventListener("click", () => sendScoring(`/scoring/${matchId}/undo`, {}));
load().catch(err => showMessage(err.message, true));
