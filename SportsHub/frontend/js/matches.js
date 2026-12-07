const matchForm = document.getElementById("matchForm");
const matchesList = document.getElementById("matchesList");
let matches = [];
async function loadMatches() {
    const [teams, ms] = await Promise.all([api("/teams"), api("/matches")]);
    const opts = '<option value="">Select team</option>' + teams.map(t => `<option value="${t.id}">${escapeHtml(t.name)}</option>`).join("");
    document.getElementById("team1").innerHTML = opts;
    document.getElementById("team2").innerHTML = opts;
    matches = ms; matchesList.innerHTML = "";
    if (!matches.length) matchesList.innerHTML = '<p class="muted">No matches scheduled yet.</p>';
    matches.forEach(m => {
        const a = m.innings?.[0] || m.score || {runs:0,wickets:0,overs:"0.0"};
        const b = m.innings?.[1] || {runs:0,wickets:0,overs:"0.0"};
        const el = document.createElement("article"); el.className = "item";
        el.innerHTML = `<div><h3>${escapeHtml(m.team1)} vs ${escapeHtml(m.team2)}</h3><p>${escapeHtml(m.date)} · ${escapeHtml(m.venue)} · ${m.overs_limit || 20} overs · ${escapeHtml(m.status)}</p><p>${escapeHtml(m.team1)}: ${a.runs}/${a.wickets} (${a.overs})</p><p>${escapeHtml(m.team2)}: ${b.runs}/${b.wickets} (${b.overs})</p>${m.result ? `<strong>${escapeHtml(m.result.message)}</strong>` : ""}</div><div class="actions"><a class="btn btn-small" href="/pages/live-score.html?match=${m.id}">Open Scoreboard</a><button class="btn-small danger" data-delete="${m.id}">Delete</button></div>`;
        matchesList.appendChild(el);
    });
}
matchForm.addEventListener("submit", async e => {
    e.preventDefault();
    try {
        const body = {team1_id:document.getElementById("team1").value, team2_id:document.getElementById("team2").value, date:document.getElementById("matchDate").value, venue:document.getElementById("venue").value.trim(), overs_limit:Number(document.getElementById("oversLimit").value)};
        await api("/matches", {method:"POST", body:JSON.stringify(body)});
        matchForm.reset(); showMessage("Match created successfully."); await loadMatches();
    } catch (err) { showMessage(err.message, true); }
});
matchesList.addEventListener("click", async e => {
    const id = e.target.dataset.delete;
    if (id && confirm("Delete this match and its scorecard?")) {
        try { await api(`/matches/${id}`, {method:"DELETE"}); await loadMatches(); }
        catch (err) { showMessage(err.message, true); }
    }
});
loadMatches().catch(e => showMessage(e.message, true));
