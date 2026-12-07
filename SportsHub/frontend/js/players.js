const playerForm = document.getElementById("playerForm");
const playerList = document.getElementById("playersList");
const teamSelect = document.getElementById("playerTeam");
const filterSelect = document.getElementById("teamFilter");
let players = [];
let teams = [];

async function loadPlayers() {
    [teams, players] = await Promise.all([api("/teams"), api("/players")]);
    teamSelect.innerHTML = '<option value="">Select team</option>' + teams.map(t => `<option value="${t.id}">${escapeHtml(t.name)}</option>`).join("");
    filterSelect.innerHTML = '<option value="all">All teams</option>' + teams.map(t => `<option value="${t.id}">${escapeHtml(t.name)}</option>`).join("");
    renderPlayers();
}

function renderPlayers() {
    const selected = filterSelect.value || "all";
    const visible = selected === "all" ? players : players.filter(p => p.team_id === selected);
    playerList.innerHTML = "";
    if (!visible.length) {
        playerList.innerHTML = '<p class="muted">No players registered for this team yet.</p>';
        return;
    }
    const groups = selected === "all" ? teams : teams.filter(t => t.id === selected);
    groups.forEach(team => {
        const teamPlayers = visible.filter(p => p.team_id === team.id);
        if (!teamPlayers.length) return;
        const section = document.createElement("section");
        section.innerHTML = `<h2>${escapeHtml(team.name)}</h2>`;
        const group = document.createElement("div"); group.className = "list";
        teamPlayers.forEach(p => {
            const el = document.createElement("article"); el.className = "item";
            el.innerHTML = `<div><h3>${escapeHtml(p.name)}</h3><p>${escapeHtml(p.role)} · Age: ${escapeHtml(p.age || "Not provided")}</p></div><button class="btn-small danger" data-delete="${p.id}">Delete</button>`;
            group.appendChild(el);
        });
        section.appendChild(group); playerList.appendChild(section);
    });
}

playerForm.addEventListener("submit", async e => {
    e.preventDefault();
    try {
        await api("/players", {method:"POST", body:JSON.stringify({name:document.getElementById("playerName").value.trim(), age:document.getElementById("playerAge").value, role:document.getElementById("playerRole").value, team_id:teamSelect.value})});
        playerForm.reset(); showMessage("Player added to the selected team."); await loadPlayers();
    } catch (err) { showMessage(err.message, true); }
});
filterSelect.addEventListener("change", renderPlayers);
playerList.addEventListener("click", async e => {
    const id = e.target.dataset.delete;
    if (id && confirm("Delete this player?")) {
        try { await api(`/players/${id}`, {method:"DELETE"}); await loadPlayers(); }
        catch (err) { showMessage(err.message, true); }
    }
});
loadPlayers().catch(e => showMessage(e.message, true));
