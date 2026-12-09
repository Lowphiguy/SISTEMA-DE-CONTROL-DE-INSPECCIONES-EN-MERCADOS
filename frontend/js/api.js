// Sesión (token JWT) y llamadas a la API. Lo usan todas las páginas.
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function guardarSesion(token, inspector) {
  localStorage.setItem("token", token);
  localStorage.setItem("inspector", JSON.stringify(inspector));
}
function obtenerToken() { return localStorage.getItem("token"); }
function obtenerInspector() {
  try { return JSON.parse(localStorage.getItem("inspector")); } catch (e) { return null; }
}
function cerrarSesion() {
  localStorage.removeItem("token");
  localStorage.removeItem("inspector");
  window.location.href = "index.html";
}

// Llama a la API con el token. Si el token venció (401), vuelve al login.
// Devuelve { ok, status, datos } o null si la sesión terminó.
async function apiFetch(ruta, opciones = {}) {
  const headers = { "Content-Type": "application/json", ...(opciones.headers || {}) };
  const token = obtenerToken();
  if (token) headers["Authorization"] = "Bearer " + token;
  const respuesta = await fetch(API_URL + ruta, { ...opciones, headers });
  if (respuesta.status === 401 && !ruta.startsWith("/auth/login")) { cerrarSesion(); return null; }
  const datos = await respuesta.json().catch(() => ({}));
  return { ok: respuesta.ok, status: respuesta.status, datos };
}
