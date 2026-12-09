if (obtenerToken()) window.location.href = "panel.html";
const formulario = document.getElementById("form-login");
const aviso = document.getElementById("aviso");
const boton = document.getElementById("btn-ingresar");
const mostrarError = (t) => { aviso.textContent = t; aviso.classList.remove("d-none"); };

formulario.addEventListener("submit", async (e) => {
  e.preventDefault();
  aviso.classList.add("d-none");
  boton.disabled = true;
  boton.textContent = "Ingresando...";
  try {
    const res = await apiFetch("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username: document.getElementById("username").value.trim(), password: document.getElementById("password").value }),
    });
    if (res.ok) { guardarSesion(res.datos.access_token, res.datos.inspector); window.location.href = "panel.html"; return; }
    mostrarError(res.status === 401 ? "Usuario o contraseña incorrectos. Revisa los datos e intenta de nuevo." : res.datos.error || "No se pudo iniciar sesión.");
  } catch (err) {
    mostrarError("No se pudo conectar con el servidor. Comprueba que Flask esté corriendo en el puerto 5000.");
  }
  boton.disabled = false;
  boton.textContent = "Ingresar";
});
