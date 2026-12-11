# Sistema de Control de Inspecciones en Mercados

Proyecto N.º 14 de Programación Web III (INF-133), Carrera de Informática, UMSA.

Sistema web para programar inspecciones en los puestos de un mercado, registrar las faltas encontradas, hacer seguimiento a su corrección y sacar reportes.

Backend en Flask, frontend en HTML, Bootstrap y JavaScript, y base de datos en MySQL / MariaDB.

## Requisitos

- Python 3.10 o superior
- MySQL o MariaDB
- VS Code con la extensión Live Server

## Instalar dependencias

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Configuración

Copiar el archivo `.env.example` como `.env` y poner los datos de conexión a MySQL. Si se usa XAMPP con el usuario root sin contraseña.

## Crear la base de datos

La base se crea con un script SQL. Con MySQL encendido, importar `database/inspeccion_mercado.sql` desde phpMyAdmin (pestaña Importar) o desde la consola:

```
mysql -u root -p < database/inspeccion_mercado.sql
```

Esto crea la base `inspecciones_mercado` con sus tablas y datos de prueba. También está `database/backup.sql`, que es el respaldo completo.

## Correr el servidor

```
python -m app.main
```

El servidor queda en http://127.0.0.1:5000. Para comprobar que funciona, entrar a http://127.0.0.1:5000/api/health

## Abrir el frontend

En VS Code, abrir `frontend/index.html` con "Open with Live Server".

## Usuario de prueba

- Usuario: `admin`
- Contraseña: `Admin123*`

Para probar el rol de inspector, se puede crear un usuario nuevo desde el módulo Inspectores con la cuenta admin.