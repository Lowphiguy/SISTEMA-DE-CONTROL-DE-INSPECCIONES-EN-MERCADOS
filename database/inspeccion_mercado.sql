-- =====================================================================
-- Sistema de Control de Inspecciones en Mercados
-- Script de creación de la base de datos (DDL) y datos iniciales (DML)
-- Motor: MySQL 8.0+ / MariaDB 10.4+   Codificación: utf8mb4
-- El script puede ejecutarse varias veces: borra y vuelve a crear las
-- tablas, dejando la base con los datos iniciales.
-- =====================================================================

SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS inspecciones_mercado
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;
USE inspecciones_mercado;

DROP TABLE IF EXISTS observacion;
DROP TABLE IF EXISTS inspeccion;
DROP TABLE IF EXISTS inspector;
DROP TABLE IF EXISTS puesto;
DROP TABLE IF EXISTS comerciante;
DROP TABLE IF EXISTS sector;

CREATE TABLE sector (
    idSector     INT AUTO_INCREMENT PRIMARY KEY,
    nombre       VARCHAR(60)  NOT NULL UNIQUE,
    descripcion  VARCHAR(200)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE comerciante (
    idComerciante INT AUTO_INCREMENT PRIMARY KEY,
    nombres       VARCHAR(60) NOT NULL,
    apellidos     VARCHAR(60) NOT NULL,
    ci            VARCHAR(15) NOT NULL UNIQUE,
    telefono      VARCHAR(15)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE puesto (
    idPuesto      INT AUTO_INCREMENT PRIMARY KEY,
    numeroPuesto  VARCHAR(10)  NOT NULL UNIQUE,
    actividad     VARCHAR(100) NOT NULL,
    ubicacion     VARCHAR(100),
    horario       VARCHAR(40),
    idSector      INT NOT NULL,
    idComerciante INT NOT NULL,
    FOREIGN KEY (idSector) REFERENCES sector(idSector),
    FOREIGN KEY (idComerciante) REFERENCES comerciante(idComerciante)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE inspector (
    idInspector  INT AUTO_INCREMENT PRIMARY KEY,
    nombres      VARCHAR(60)  NOT NULL,
    apellidos    VARCHAR(60)  NOT NULL,
    ci           VARCHAR(15)  NOT NULL UNIQUE,
    telefono     VARCHAR(15),
    username     VARCHAR(30)  NOT NULL UNIQUE,
    passwordHash VARCHAR(255) NOT NULL,
    rol          VARCHAR(20)  NOT NULL,
    CONSTRAINT chk_inspector_rol CHECK (rol IN ('admin', 'inspector'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE inspeccion (
    idInspeccion INT AUTO_INCREMENT PRIMARY KEY,
    motivo       VARCHAR(100) NOT NULL,
    fecha        DATE NOT NULL,
    hora         TIME NOT NULL,
    estado       VARCHAR(20) NOT NULL,
    idPuesto     INT NOT NULL,
    idInspector  INT NOT NULL,
    FOREIGN KEY (idPuesto) REFERENCES puesto(idPuesto),
    FOREIGN KEY (idInspector) REFERENCES inspector(idInspector),
    CONSTRAINT chk_inspeccion_estado CHECK (estado IN (
        'pendiente', 'programada', 'en_proceso', 'realizada',
        'observada', 'aprobada', 'cerrada', 'cancelada'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE INDEX idx_inspeccion_fecha  ON inspeccion (fecha);
CREATE INDEX idx_inspeccion_estado ON inspeccion (estado);


CREATE TABLE observacion (
    idObservacion            INT AUTO_INCREMENT PRIMARY KEY,
    descripcion              VARCHAR(300) NOT NULL,
    gravedad                 VARCHAR(20)  NOT NULL,
    estado                   VARCHAR(20)  NOT NULL,
    tipoSancion              VARCHAR(80),
    fechaLimite              DATE NOT NULL,
    fechaCorreccion          DATE,
    detalleCorreccion        VARCHAR(300),
    idInspeccion             INT NOT NULL,
    idInspeccionVerificacion INT,
    FOREIGN KEY (idInspeccion) REFERENCES inspeccion(idInspeccion),
    FOREIGN KEY (idInspeccionVerificacion) REFERENCES inspeccion(idInspeccion),
    CONSTRAINT chk_observacion_gravedad CHECK (gravedad IN ('leve', 'moderada', 'grave', 'critica')),
    CONSTRAINT chk_observacion_estado   CHECK (estado IN ('pendiente', 'en_proceso', 'corregida', 'vencida'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE INDEX idx_observacion_estado ON observacion (estado);


INSERT INTO sector (nombre, descripcion) VALUES
('Abarrotes', 'Venta de productos secos y envasados'),
('Carnes', 'Carnes rojas, pollo y embutidos'),
('Frutas y verduras', 'Productos frescos del campo'),
('Comidas', 'Puestos de comida preparada');

INSERT INTO comerciante (nombres, apellidos, ci, telefono) VALUES
('Emanuel Adrian', 'Acho Lugarani',    '12895989', '62394969'),
('Nuriel Ramiro',  'Cabrera Carvajal', '9875445',  '69794898'),
('Adai Soledad',   'Copa Burgoa',      '9209260',  '77252959'),
('Gaston',         'Mamani Perez',     '1546009',  '73721830'),
('Luna Mariana',   'Calatayud',        '9252050',  '70680585'),
('Sharon Nicole',  'Calani Burgoa',    '7345678',  '76789012'),
('Aron Eduardo',   'Apaza del Rio',    '9012345',  '77890123'),
('Salome Luciana', 'Mendoza Cruz',     '6012987',  '78901234');

INSERT INTO puesto (numeroPuesto, actividad, ubicacion, horario, idSector, idComerciante) VALUES
('A-01', 'Venta de arroz, fideo y azúcar', 'Pasillo central, lado norte',  '06:00 - 18:00', 1, 1),
('A-02', 'Venta de aceites y enlatados',   'Pasillo central, lado sur',    '06:00 - 18:00', 1, 2),
('C-01', 'Carnicería de res',              'Nave de carnes, entrada',      '05:30 - 15:00', 2, 3),
('C-02', 'Venta de pollo y embutidos',     'Nave de carnes, fondo',        '05:30 - 15:00', 2, 4),
('F-01', 'Venta de frutas de estación',    'Patio de frutas, fila 1',      '06:00 - 17:00', 3, 5),
('F-02', 'Venta de verduras y hortalizas', 'Patio de frutas, fila 2',      '06:00 - 17:00', 3, 6),
('F-03', 'Venta de papa y chuño',          'Patio de frutas, fila 3',      '06:00 - 17:00', 3, 1),
('D-01', 'Almuerzos y sopas',              'Sector gastronómico, mesa 1',  '07:00 - 16:00', 4, 7),
('D-02', 'Salteñas y jugos',               'Sector gastronómico, mesa 2',  '07:00 - 14:00', 4, 8),
('D-03', 'Comida rápida',                  'Sector gastronómico, mesa 3',  '10:00 - 20:00', 4, 7);

INSERT INTO inspector (nombres, apellidos, ci, telefono, username, passwordHash, rol) VALUES
('Teresa',  'Ramos Moya',    '4567890', '79012345', 'admin',   'scrypt:32768:8:1$PdlMqLhq1ClEmUnA$d781aa1da306f376f022b78516abe668a412a07bdaa87b19bebf3e05d369bf9596e62b0d2e4a9e29792e720d94feee452b3ca5f36dbad7c106d661a3f7a05249', 'admin'),
('Silvia',  'Torrez Quispe', '5678901', '70123456', 'storrez', 'scrypt:32768:8:1$3ZRSfFyhmLwFdYyL$39faea6c4deb35168fd820d0dbb63839c815f048d986ebf725a860802f3623918b3ea9ba145bd98d7d2c2690e3ade633b4c4c5e86ebdd84f1323b597fbfc2787', 'inspector'),
('Marco',   'Villca Nina',   '6901234', '71098765', 'mvillca', 'scrypt:32768:8:1$3ZRSfFyhmLwFdYyL$39faea6c4deb35168fd820d0dbb63839c815f048d986ebf725a860802f3623918b3ea9ba145bd98d7d2c2690e3ade633b4c4c5e86ebdd84f1323b597fbfc2787', 'inspector');

INSERT INTO inspeccion (motivo, fecha, hora, estado, idPuesto, idInspector) VALUES
('Control de rutina',            '2026-10-05', '09:00:00', 'realizada',  3, 2),
('Control de rutina',            '2026-10-05', '10:30:00', 'realizada',  4, 2),
('Denuncia de clientes',         '2026-10-12', '08:30:00', 'realizada',  8, 3),
('Control de higiene',           '2026-10-19', '09:15:00', 'realizada',  9, 3),
('Control de rutina',            '2026-10-26', '11:00:00', 'realizada',  5, 2),
('Verificación de correcciones', '2026-11-09', '09:00:00', 'realizada',  3, 2),
('Control de pesas y medidas',   '2026-11-16', '10:00:00', 'realizada',  1, 3),
('Verificación de correcciones', '2026-11-18', '09:30:00', 'realizada',  8, 3),
('Control de rutina',            '2026-11-20', '08:45:00', 'cancelada',  6, 2),
('Control de rutina',            '2026-11-27', '09:00:00', 'programada', 7, 3),
('Control de higiene',           '2026-12-02', '10:00:00', 'programada', 10, 2),
('Verificación de correcciones', '2026-12-04', '09:30:00', 'programada', 4, 2);

INSERT INTO observacion (
    descripcion, gravedad, estado, tipoSancion, fechaLimite,
    fechaCorreccion, detalleCorreccion, idInspeccion, idInspeccionVerificacion
) VALUES
('Carne expuesta sin refrigeración',         'grave',    'corregida', 'Multa de 200 Bs',           '2026-10-19', '2026-11-02', 'Se instaló una vitrina refrigerada',             1, 6),
('Balanza sin certificación vigente',        'moderada', 'pendiente', 'Advertencia escrita',       '2026-12-03', NULL,         NULL,                                             2, NULL),
('Falta de higiene en utensilios de cocina', 'grave',    'corregida', 'Suspensión por 2 días',     '2026-10-26', '2026-10-24', 'Se realizó limpieza y se capacitó al personal',  3, 8),
('Basura acumulada junto al puesto',         'leve',     'corregida', NULL,                        '2026-10-30', '2026-10-28', 'Se colocó un basurero con tapa',                 3, 8),
('Alimentos sin cubrir',                     'moderada', 'pendiente', 'Multa de 100 Bs',           '2026-11-25', NULL,         NULL,                                             4, NULL),
('Licencia de funcionamiento no visible',    'leve',     'corregida', 'Advertencia escrita',       '2026-11-10', '2026-11-08', 'Se exhibió la licencia en un lugar visible',     5, NULL),
('Pesas sin sello de calibración',           'moderada', 'pendiente', 'Multa de 150 Bs',           '2026-12-07', NULL,         NULL,                                             7, NULL),
('Piso resbaloso en el pasillo del puesto',  'leve',     'pendiente', NULL,                        '2026-12-01', NULL,         NULL,                                             6, NULL),
('Conexión eléctrica expuesta',              'grave',    'pendiente', 'Suspensión hasta corregir', '2026-11-30', NULL,         NULL,                                             8, NULL);
