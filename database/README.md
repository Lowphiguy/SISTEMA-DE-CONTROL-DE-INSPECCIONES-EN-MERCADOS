# Base de datos
Base de datos `inspecciones_mercado` en MySQL / MariaDB, con codificación utf8mb4.

## Archivos
- `inspeccion_mercado.sql`: crea la base, las tablas y carga datos de prueba. Se puede ejecutar varias veces.
- `backup.sql`: respaldo completo sacado con mysqldump.

Para importar cualquiera de los dos se puede usar phpMyAdmin o la consola:
```
mysql -u root -p < database/inspeccion_mercado.sql
```

## Tablas
- **sector**: zonas del mercado (Abarrotes, Carnes, etc.).
- **comerciante**: responsables de los puestos. El CI no se puede repetir.
- **puesto**: cada puesto del mercado, pertenece a un sector y a un comerciante.
- **inspector**: usuarios del sistema, con rol `admin` o `inspector`. La contraseña se guarda como hash.
- **inspeccion**: visitas a los puestos, con fecha, hora y estado.
- **observacion**: faltas encontradas en una inspección, con su gravedad, sanción y fecha límite para corregir.

## Relaciones
- Un sector tiene muchos puestos.
- Un comerciante puede tener varios puestos.
- Un puesto puede tener muchas inspecciones.
- Un inspector hace muchas inspecciones.
- Una inspección puede tener muchas observaciones.
- Una observación puede tener una inspección de verificación, que es la visita donde se revisó que se corrigió.