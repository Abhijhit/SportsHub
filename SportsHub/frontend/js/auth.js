document.addEventListener("DOMContentLoaded",()=>{
 const register=document.getElementById("registerForm");
 if(register) register.addEventListener("submit",async e=>{
  e.preventDefault();const name=document.getElementById("name").value.trim(),email=document.getElementById("email").value.trim(),password=document.getElementById("password").value,confirm=document.getElementById("confirmPassword").value;
  if(password!==confirm){showMessage("Passwords do not match.",true);return}
  try{await api("/auth/register",{method:"POST",body:JSON.stringify({name,email,password})});showMessage("Account created. You can now log in.");register.reset()}catch(err){showMessage(err.message,true)}
 });
 const login=document.getElementById("loginForm");
 if(login) login.addEventListener("submit",async e=>{
  e.preventDefault();try{const result=await api("/auth/login",{method:"POST",body:JSON.stringify({email:document.getElementById("email").value,password:document.getElementById("password").value})});localStorage.setItem("sportshubUser",JSON.stringify(result.user));location.href="/pages/dashboard.html"}catch(err){showMessage(err.message,true)}
 });
});
