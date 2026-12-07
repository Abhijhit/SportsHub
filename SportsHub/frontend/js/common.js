const API = "";
function getUser(){try{return JSON.parse(localStorage.getItem("sportshubUser")||"null")}catch{return null}}
function authHeaders(){const u=getUser();return u?{"X-User-Email":u.email}:{}}
async function api(path, options={}) {
  const response=await fetch(API+"/api"+path,{...options,headers:{"Content-Type":"application/json",...authHeaders(),...(options.headers||{})}});
  const data=await response.json().catch(()=>({}));
  if(!response.ok) throw new Error(data.error||"Request failed");
  return data;
}
function showMessage(text,isError=false){const el=document.getElementById("message");if(el){el.textContent=text;el.style.color=isError?"#fca5a5":"#86efac";}}
function escapeHtml(value){return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
