MODULOS.puestos = {
  titulo: "Puestos", ruta: "/puestos", id: "idPuesto", buscar: true, escritura: ["admin"],
  columnas: [
    { k: "numeroPuesto", t: "N.º" }, { k: "actividad", t: "Actividad" }, { k: "ubicacion", t: "Ubicación" },
    { k: "horario", t: "Horario" }, { k: "sectorNombre", t: "Sector" }, { k: "comercianteNombre", t: "Responsable" },
  ],
  campos: [
    { k: "numeroPuesto", t: "N.º de puesto", req: true }, { k: "actividad", t: "Actividad", req: true },
    { k: "ubicacion", t: "Ubicación" }, { k: "horario", t: "Horario" },
    { k: "idSector", t: "Sector", req: true, sel: { ruta: "/sectores", id: "idSector", txt: (o) => o.nombre } },
    { k: "idComerciante", t: "Responsable", req: true, sel: { ruta: "/comerciantes", id: "idComerciante", txt: (o) => `${o.nombres} ${o.apellidos} (${o.ci})` } },
  ],
};
