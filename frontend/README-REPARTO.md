# Frontend: reparto del trabajo

Requisito del enunciado: HTML + Bootstrap + JavaScript (sin frameworks). Se abre con **Go Live** de VS Code
y necesita Flask corriendo en el puerto 5000 (el CORS ya está activo en el backend).

## Mitad 1 (hecha): base + problema 1 (puestos, sectores y responsables)
- Login con JWT, menú lateral por rol, panel principal.
- `js/crud.js`: motor CRUD genérico (listar, buscar, filtrar, crear, editar, eliminar, selects).
- Módulos: `js/modulos/sectores.js`, `comerciantes.js`, `puestos.js`.

## Mitad 2 (compañero): problemas 2, 3, 4 y 5
1. `js/modulos/inspectores.js` (solo admin; en el alta pide `username` y `password`).
2. `js/modulos/inspecciones.js`: campos motivo, fecha (`tipo: "date"`), hora (`tipo: "time"`),
   estado (`opciones: [...]`), idPuesto (`sel`) e idInspector. Filtros por `estado` y `fecha`.
3. `js/modulos/observaciones.js`: gravedad, estado, fechaLimite, etc. Botón "Registrar corrección"
   con `botonesFila` que llame a `PATCH /observaciones/<id>/corregir`.
4. `reportes.html`: reportes por sector, estado y fecha (falta el endpoint en el backend).
5. Agregar sus `<script>` en `modulo.html`, donde dice COMPAÑERO.

Cada módulo es un objeto como este (mira `puestos.js` de ejemplo):
```js
MODULOS.nombre = { titulo, ruta: "/api-ruta", id: "idCampo", buscar: true, escritura: ["admin"],
  filtros: [{ k: "estado", t: "Estado", opciones: ["pendiente"] }],
  columnas: [{ k: "campo", t: "Título" }],
  campos: [{ k: "campo", t: "Título", req: true }] };
```
