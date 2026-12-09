const ESTADOS_INSPECCION = ["pendiente", "programada", "en_proceso", "realizada", "observada", "aprobada", "cerrada", "cancelada"];
MODULOS.inspecciones = {
  titulo: "Inspecciones", ruta: "/inspecciones", id: "idInspeccion", escritura: ["admin", "inspector"],
  filtros: [{ k: "estado", t: "Estado", opciones: ESTADOS_INSPECCION }, { k: "fecha", t: "Fecha", tipo: "date" }],
  columnas: [
    { k: "fecha", t: "Fecha" }, { k: "hora", t: "Hora" }, { k: "motivo", t: "Motivo" }, { k: "estado", t: "Estado" },
    { k: "numeroPuesto", t: "Puesto" }, { k: "sectorNombre", t: "Sector" }, { k: "inspectorNombre", t: "Inspector" },
  ],
  campos: [
    { k: "motivo", t: "Motivo", req: true },
    { k: "fecha", t: "Fecha", tipo: "date", req: true },
    { k: "hora", t: "Hora", tipo: "time", req: true },
    { k: "estado", t: "Estado", opciones: ESTADOS_INSPECCION },
    { k: "idPuesto", t: "Puesto", req: true, sel: { ruta: "/puestos", id: "idPuesto", txt: (o) => `${o.numeroPuesto} · ${o.actividad}` } },
    // propio: el inspector no elige; se asigna a sí mismo. El admin sí elige (solo él puede listar inspectores).
    { k: "idInspector", t: "Inspector", req: true, propio: true, sel: { ruta: "/inspectores", id: "idInspector", txt: (o) => `${o.nombres} ${o.apellidos}` } },
  ],
};
