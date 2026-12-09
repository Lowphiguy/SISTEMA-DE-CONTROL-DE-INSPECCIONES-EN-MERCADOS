MODULOS.observaciones = {
  titulo: "Observaciones", ruta: "/observaciones", id: "idObservacion", escritura: ["admin", "inspector"],
  filtros: [
    { k: "estado", t: "Estado", opciones: ["pendiente", "en_proceso", "corregida", "vencida"] },
    { k: "gravedad", t: "Gravedad", opciones: ["leve", "moderada", "grave", "critica"] },
  ],
  columnas: [
    { k: "numeroPuesto", t: "Puesto" }, { k: "descripcion", t: "Descripción" }, { k: "gravedad", t: "Gravedad" },
    { k: "estado", t: "Estado" }, { k: "tipoSancion", t: "Sanción" }, { k: "fechaLimite", t: "Fecha límite" },
    { k: "fechaCorreccion", t: "Corregida el" },
  ],
  campos: [
    { k: "descripcion", t: "Descripción", req: true },
    { k: "gravedad", t: "Gravedad", opciones: ["leve", "moderada", "grave", "critica"] },
    { k: "estado", t: "Estado", opciones: ["pendiente", "en_proceso", "corregida", "vencida"] },
    { k: "tipoSancion", t: "Tipo de sanción" },
    { k: "fechaLimite", t: "Fecha límite de corrección", tipo: "date", req: true },
    { k: "idInspeccion", t: "Inspección", req: true, sel: { ruta: "/inspecciones", id: "idInspeccion", txt: (o) => `#${o.idInspeccion} · puesto ${o.numeroPuesto} · ${o.fecha}` } },
  ],
  // Problema 4: seguimiento y corrección de observaciones
  botonesFila: [{
    t: "Registrar corrección",
    fn: async (fila, recargar, aviso) => {
      const detalle = prompt("Describe cómo se corrigió la observación:");
      if (!detalle || !detalle.trim()) return;
      const r = await apiFetch(`/observaciones/${fila.idObservacion}/corregir`, { method: "PATCH", body: JSON.stringify({ detalleCorreccion: detalle.trim() }) });
      if (r) aviso(r.ok ? r.datos.message || "Corrección registrada." : r.datos.error || "No se pudo registrar.", r.ok ? "success" : "danger");
      recargar();
    },
  }],
};
