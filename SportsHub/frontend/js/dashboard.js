document.addEventListener("DOMContentLoaded",async()=>{
 document.getElementById("logout").addEventListener("click",()=>{localStorage.removeItem("sportshubUser");location.href="/pages/login.html"});
 try{
  const [teams,players,matches]=await Promise.all([api("/teams"),api("/players"),api("/matches")]);
  document.getElementById("totalTeams").textContent=teams.length;
  document.getElementById("totalPlayers").textContent=players.length;
  document.getElementById("totalMatches").textContent=matches.length;
  document.getElementById("liveMatches").textContent=matches.filter(m=>m.status==="Live").length;
 }catch(e){showMessage(e.message,true)}
});
