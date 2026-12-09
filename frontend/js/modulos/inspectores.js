MODULOS.inspectores = {
  titulo: "Inspectores", ruta: "/inspectores", id: "idInspector", buscar: true, escritura: ["admin"],
  filtros: [{ k: "rol", t: "Rol", opciones: ["admin", "inspector"] }],
  columnas: [
    { k: "nombres", t: "Nombres" }, { k: "apellidos", t: "Apellidos" }, { k: "ci", t: "CI" },
    { k: "telefono", t: "Teléfono" }, { k: "username", t: "Usuario" }, { k: "rol", t: "Rol" },
  ],
  campos: [
    { k: "nombres", t: "Nombres", req: true }, { k: "apellidos", t: "Apellidos", req: true },
    { k: "ci", t: "CI", req: true }, { k: "telefono", t: "Teléfono" },
    { k: "username", t: "Usuario", req: true },
    { k: "password", t: "Contraseña (al editar, vacía = no cambia)", tipo: "password", reqAlta: true },
    { k: "rol", t: "Rol", opciones: ["inspector", "admin"] },
  ],
};
