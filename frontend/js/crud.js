// Motor CRUD genérico. Cada módulo (js/modulos/*.js) solo declara su configuración.
const MODULOS = {};

async function iniciarModulo() {
  const clave = new URLSearchParams(location.search).get("m");
  const mod = MODULOS[clave];
  const cont = montarLayout(clave, mod ? mod.titulo : "Módulo");
  if (!mod) { cont.innerHTML = '<div class="alert alert-warning">Este módulo todavía no está implementado.</div>'; return; }

  const rol = (obtenerInspector() || {}).rol;
  const puedeEscribir = !mod.escritura || mod.escritura.includes(rol);
  const filtros = mod.filtros || [];
  let filas = [], editando = null;
  const opcionesSel = {};

  cont.innerHTML = `
    <div class="d-flex flex-wrap gap-2 align-items-end mb-3">
      ${mod.buscar ? '<input id="f-buscar" class="form-control w-auto" placeholder="Buscar...">' : ""}
      ${filtros.map((f) => `<div><label class="form-label small mb-0">${f.t}</label>${f.opciones
        ? `<select class="form-select" data-f="${f.k}"><option value="">Todos</option>${f.opciones.map((o) => `<option>${o}</option>`).join("")}</select>`
        : `<input type="${f.tipo || "text"}" class="form-control" data-f="${f.k}">`}</div>`).join("")}
      <button id="btn-filtrar" class="btn btn-outline-secondary">Filtrar</button>
      ${puedeEscribir ? '<button id="btn-nuevo" class="btn btn-oro ms-auto">Nuevo registro</button>' : ""}
    </div>
    <div id="aviso"></div>
    <div class="table-responsive bg-white border rounded"><table class="table table-hover mb-0">
      <thead><tr>${mod.columnas.map((c) => `<th>${c.t}</th>`).join("")}${puedeEscribir ? "<th></th>" : ""}</tr></thead>
      <tbody id="filas"></tbody></table></div>
    <div class="modal fade" id="modal"><div class="modal-dialog"><form class="modal-content" id="form">
      <div class="modal-header"><h5 class="modal-title" id="modal-titulo"></h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
      <div class="modal-body" id="modal-cuerpo"></div>
      <div class="modal-footer"><button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancelar</button><button class="btn btn-oro">Guardar</button></div>
    </form></div></div>`;

  const modal = new bootstrap.Modal(document.getElementById("modal"));
  const aviso = (txt, tipo = "success") => {
    document.getElementById("aviso").innerHTML = `<div class="alert alert-${tipo} alert-dismissible">${esc(txt)}<button class="btn-close" data-bs-dismiss="alert"></button></div>`;
  };

  async function cargar() {
    const p = new URLSearchParams();
    const b = document.getElementById("f-buscar");
    if (b && b.value.trim()) p.set("buscar", b.value.trim());
    cont.querySelectorAll("[data-f]").forEach((el) => el.value && p.set(el.dataset.f, el.value));
    const r = await apiFetch(mod.ruta + (p.toString() ? "?" + p : ""));
    if (!r) return;
    if (!r.ok) return aviso(r.datos.error || "No se pudieron cargar los datos.", "danger");
    filas = r.datos.data;
    const botones = (mod.botonesFila || []).map((b, j) => `<button class="btn btn-sm btn-outline-secondary" data-acc="x${j}" data-i="@">${b.t}</button>`).join(" ");
    document.getElementById("filas").innerHTML = filas.length
      ? filas.map((f, i) => `<tr>${mod.columnas.map((c) => `<td>${esc(c.f ? c.f(f) : f[c.k] ?? "—")}</td>`).join("")}${puedeEscribir
        ? `<td class="text-nowrap text-end">${botones.replaceAll('"@"', `"${i}"`)} <button class="btn btn-sm btn-outline-primary" data-acc="editar" data-i="${i}">Editar</button> <button class="btn btn-sm btn-outline-danger" data-acc="borrar" data-i="${i}">Eliminar</button></td>` : ""}</tr>`).join("")
      : `<tr><td colspan="${mod.columnas.length + 1}" class="text-center text-secondary py-4">No hay registros.</td></tr>`;
  }

  async function abrirForm(fila) {
    editando = fila;
    const campos = mod.campos.filter((c) => !(c.propio && rol !== "admin")); // el inspector no elige inspector
    document.getElementById("modal-titulo").textContent = fila ? "Editar registro" : "Nuevo registro";
    for (const c of campos) {
      if (c.sel && !opcionesSel[c.k]) { const r = await apiFetch(c.sel.ruta); opcionesSel[c.k] = r && r.ok ? r.datos.data : []; }
    }
    document.getElementById("modal-cuerpo").innerHTML = '<div id="modal-aviso"></div>' + campos.map((c) => {
      const v = fila ? fila[c.k] ?? "" : c.defecto ?? "";
      const req = c.req || (c.reqAlta && !fila) ? "required" : "";
      const input = c.sel
        ? `<select class="form-select" name="${c.k}" ${req}><option value="">Selecciona...</option>${opcionesSel[c.k].map((o) => `<option value="${o[c.sel.id]}" ${String(o[c.sel.id]) === String(v) ? "selected" : ""}>${esc(c.sel.txt(o))}</option>`).join("")}</select>`
        : c.opciones
          ? `<select class="form-select" name="${c.k}">${c.opciones.map((o) => `<option ${o === v ? "selected" : ""}>${o}</option>`).join("")}</select>`
          : `<input class="form-control" type="${c.tipo || "text"}" name="${c.k}" value="${c.tipo === "password" ? "" : esc(v)}" ${req}>`;
      return `<div class="mb-3"><label class="form-label">${c.t}${c.req ? " *" : ""}</label>${input}</div>`;
    }).join("");
    modal.show();
  }

  document.getElementById("form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const cuerpo = {};
    new FormData(e.target).forEach((v, k) => { cuerpo[k] = v; });
    mod.campos.forEach((c) => {
      if (c.tipo === "password" && !cuerpo[c.k]) delete cuerpo[c.k]; // al editar, contraseña vacía = no cambiar
      if (c.propio && rol !== "admin" && !editando) cuerpo[c.k] = String((obtenerInspector() || {}).idInspector);
    });
    const r = await apiFetch(editando ? `${mod.ruta}/${editando[mod.id]}` : mod.ruta, { method: editando ? "PUT" : "POST", body: JSON.stringify(cuerpo) });
    if (!r) return;
    if (!r.ok) { document.getElementById("modal-aviso").innerHTML = `<div class="alert alert-danger">${esc(r.datos.error || "No se pudo guardar.")}</div>`; return; }
    modal.hide();
    aviso(r.datos.message || "Guardado correctamente.");
    cargar();
  });

  cont.addEventListener("click", async (e) => {
    const b = e.target.closest("[data-acc]");
    if (!b) return;
    const fila = filas[b.dataset.i];
    if (b.dataset.acc === "editar") return abrirForm(fila);
    if (b.dataset.acc === "borrar") {
      if (!confirm("¿Eliminar este registro? Esta acción no se puede deshacer.")) return;
      const r = await apiFetch(`${mod.ruta}/${fila[mod.id]}`, { method: "DELETE" });
      if (r) { aviso(r.ok ? r.datos.message || "Registro eliminado." : r.datos.error || "No se pudo eliminar.", r.ok ? "success" : "danger"); cargar(); }
      return;
    }
    mod.botonesFila[+b.dataset.acc.slice(1)].fn(fila, cargar, aviso); // botón extra de un módulo
  });

  document.getElementById("btn-filtrar").onclick = cargar;
  cont.querySelectorAll("input[data-f], #f-buscar").forEach((i) => i.addEventListener("keydown", (e) => e.key === "Enter" && cargar()));
  const bn = document.getElementById("btn-nuevo");
  if (bn) bn.onclick = () => abrirForm(null);
  cargar();
}
