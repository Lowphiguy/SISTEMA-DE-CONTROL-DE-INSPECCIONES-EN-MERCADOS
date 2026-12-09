MODULOS.comerciantes = {
  titulo: "Comerciantes", ruta: "/comerciantes", id: "idComerciante", buscar: true, escritura: ["admin"],
  columnas: [{ k: "nombres", t: "Nombres" }, { k: "apellidos", t: "Apellidos" }, { k: "ci", t: "CI" }, { k: "telefono", t: "Teléfono" }],
  campos: [
    { k: "nombres", t: "Nombres", req: true }, { k: "apellidos", t: "Apellidos", req: true },
    { k: "ci", t: "CI", req: true }, { k: "telefono", t: "Teléfono" },
  ],
};
