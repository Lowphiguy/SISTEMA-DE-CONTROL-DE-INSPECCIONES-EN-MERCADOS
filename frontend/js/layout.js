// Menú lateral y cabecera compartidos. Cada página llama a montarLayout().
// [ enlace, texto, rol que lo ve (opcional) ]
const MENU = [
  ["panel.html", "Panel principal"],
  ["modulo.html?m=sectores", "Sectores"],
  ["modulo.html?m=comerciantes", "Comerciantes"],
  ["modulo.html?m=puestos", "Puestos"],
  ["modulo.html?m=inspecciones", "Inspecciones"],
  ["modulo.html?m=observaciones", "Observaciones"],
  ["reportes.html", "Reportes"],
  ["modulo.html?m=inspectores", "Inspectores", "admin"],
];

function montarLayout(activo, titulo) {
  if (!obtenerToken()) { window.location.href = "index.html"; return document.createElement("div"); }
  const yo = obtenerInspector() || {};
  const hrefActivo = activo === "panel" ? "panel.html" : activo === "reportes" ? "reportes.html" : "modulo.html?m=" + activo;
  const enlaces = MENU.filter(([, , solo]) => !solo || solo === yo.rol)
    .map(([href, txt]) => `<a href="${href}" class="${href === hrefActivo ? "activo" : ""}">${txt}</a>`).join("");
  document.getElementById("app").innerHTML = `
    <aside class="lateral">
      <div class="marca">Inspecciones<small>de mercado</small></div>
      <nav class="flex-grow-1">${enlaces}</nav>
      <div class="usuario"><div class="fw-semibold">${esc(yo.nombre)}</div><span class="badge text-bg-warning">${esc(yo.rol)}</span>
        <button id="btn-salir" class="btn btn-sm btn-outline-light w-100 mt-2">Cerrar sesión</button></div>
    </aside>
    <main class="principal">
      <div class="encabezado"><h1 class="h4 fw-bold m-0">${esc(titulo)}</h1></div>
      <div class="p-4" id="contenido"></div>
    </main>`;
  document.getElementById("btn-salir").onclick = cerrarSesion;
  return document.getElementById("contenido");
}
