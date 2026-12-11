-- =====================================================================
-- Respaldo completo de la base de datos inspecciones_mercado
-- Generado con mysqldump (MariaDB 10.4) y convertido a UTF-8.
-- Restaurar:  mysql -u root -p < database/backup.sql
-- =====================================================================

CREATE DATABASE IF NOT EXISTS `inspecciones_mercado`
  DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE `inspecciones_mercado`;

-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: inspecciones_mercado
-- ------------------------------------------------------
-- Server version	10.4.32-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `comerciante`
--

DROP TABLE IF EXISTS `comerciante`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `comerciante` (
  `idComerciante` int(11) NOT NULL AUTO_INCREMENT,
  `nombres` varchar(60) NOT NULL,
  `apellidos` varchar(60) NOT NULL,
  `ci` varchar(15) NOT NULL,
  `telefono` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`idComerciante`),
  UNIQUE KEY `ci` (`ci`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `comerciante`
--

LOCK TABLES `comerciante` WRITE;
/*!40000 ALTER TABLE `comerciante` DISABLE KEYS */;
INSERT INTO `comerciante` VALUES 
(1,'Emanuel Adrian','Acho Lugarani','12895989','62394969'),
(2,'Nuriel Ramiro','Cabrera Carvajal','9875445','69794898'),
(3,'Adai Soledad','Copa Burgoa','9209260','77252959'),
(4,'Gaston','Mamani Perez','1546009','73721830'),
(5,'Luna Mariana','Calatayud','9252050','70680585'),
(6,'Sharon Nicole','Calani Burgoa','7345678','76789012'),
(7,'Aron Eduardo','Apaza del Rio','9012345','77890123'),
(8,'Salome Luciana','Mendoza Cruz','6012987','78901234');
/*!40000 ALTER TABLE `comerciante` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inspeccion`
--

DROP TABLE IF EXISTS `inspeccion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `inspeccion` (
  `idInspeccion` int(11) NOT NULL AUTO_INCREMENT,
  `motivo` varchar(100) NOT NULL,
  `fecha` date NOT NULL,
  `hora` time NOT NULL,
  `estado` varchar(20) NOT NULL,
  `idPuesto` int(11) NOT NULL,
  `idInspector` int(11) NOT NULL,
  PRIMARY KEY (`idInspeccion`),
  KEY `idPuesto` (`idPuesto`),
  KEY `idInspector` (`idInspector`),
  CONSTRAINT `inspeccion_ibfk_1` FOREIGN KEY (`idPuesto`) REFERENCES `puesto` (`idPuesto`),
  CONSTRAINT `inspeccion_ibfk_2` FOREIGN KEY (`idInspector`) REFERENCES `inspector` (`idInspector`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inspeccion`
--

LOCK TABLES `inspeccion` WRITE;
/*!40000 ALTER TABLE `inspeccion` DISABLE KEYS */;
INSERT INTO `inspeccion` VALUES (1,'Control de rutina','2026-10-05','09:00:00','realizada',3,2),(2,'Control de rutina','2026-10-05','10:30:00','realizada',4,2),(3,'Denuncia de clientes','2026-10-12','08:30:00','realizada',8,3),(4,'Control de higiene','2026-10-19','09:15:00','realizada',9,3),(5,'Control de rutina','2026-10-26','11:00:00','realizada',5,2),(6,'Verificación de correcciones','2026-11-09','09:00:00','realizada',3,2),(7,'Control de pesas y medidas','2026-11-16','10:00:00','realizada',1,3),(8,'Verificación de correcciones','2026-11-18','09:30:00','realizada',8,3),(9,'Control de rutina','2026-11-20','08:45:00','cancelada',6,2),(10,'Control de rutina','2026-11-27','09:00:00','programada',7,3),(11,'Control de higiene','2026-12-02','10:00:00','programada',10,2),(12,'Verificación de correcciones','2026-12-04','09:30:00','programada',4,2);
/*!40000 ALTER TABLE `inspeccion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inspector`
--

DROP TABLE IF EXISTS `inspector`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `inspector` (
  `idInspector` int(11) NOT NULL AUTO_INCREMENT,
  `nombres` varchar(60) NOT NULL,
  `apellidos` varchar(60) NOT NULL,
  `ci` varchar(15) NOT NULL,
  `telefono` varchar(15) DEFAULT NULL,
  `username` varchar(30) NOT NULL,
  `passwordHash` varchar(255) NOT NULL,
  `rol` varchar(20) NOT NULL,
  PRIMARY KEY (`idInspector`),
  UNIQUE KEY `ci` (`ci`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inspector`
--

LOCK TABLES `inspector` WRITE;
/*!40000 ALTER TABLE `inspector` DISABLE KEYS */;
INSERT INTO `inspector` VALUES (1,'Teresa','Ramos Moya','4567890','79012345','admin','scrypt:32768:8:1$PdlMqLhq1ClEmUnA$d781aa1da306f376f022b78516abe668a412a07bdaa87b19bebf3e05d369bf9596e62b0d2e4a9e29792e720d94feee452b3ca5f36dbad7c106d661a3f7a05249','admin'),
(2,'Silvia','Torrez Quispe','5678901','70123456','storrez','scrypt:32768:8:1$3ZRSfFyhmLwFdYyL$39faea6c4deb35168fd820d0dbb63839c815f048d986ebf725a860802f3623918b3ea9ba145bd98d7d2c2690e3ade633b4c4c5e86ebdd84f1323b597fbfc2787','inspector'),
(3,'Marco','Villca Nina','6901234','71098765','mvillca','scrypt:32768:8:1$3ZRSfFyhmLwFdYyL$39faea6c4deb35168fd820d0dbb63839c815f048d986ebf725a860802f3623918b3ea9ba145bd98d7d2c2690e3ade633b4c4c5e86ebdd84f1323b597fbfc2787','inspector');
/*!40000 ALTER TABLE `inspector` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `observacion`
--

DROP TABLE IF EXISTS `observacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `observacion` (
  `idObservacion` int(11) NOT NULL AUTO_INCREMENT,
  `descripcion` varchar(300) NOT NULL,
  `gravedad` varchar(20) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `tipoSancion` varchar(80) DEFAULT NULL,
  `fechaLimite` date NOT NULL,
  `fechaCorreccion` date DEFAULT NULL,
  `detalleCorreccion` varchar(300) DEFAULT NULL,
  `idInspeccion` int(11) NOT NULL,
  `idInspeccionVerificacion` int(11) DEFAULT NULL,
  PRIMARY KEY (`idObservacion`),
  KEY `idInspeccion` (`idInspeccion`),
  KEY `idInspeccionVerificacion` (`idInspeccionVerificacion`),
  CONSTRAINT `observacion_ibfk_1` FOREIGN KEY (`idInspeccion`) REFERENCES `inspeccion` (`idInspeccion`),
  CONSTRAINT `observacion_ibfk_2` FOREIGN KEY (`idInspeccionVerificacion`) REFERENCES `inspeccion` (`idInspeccion`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `observacion`
--

LOCK TABLES `observacion` WRITE;
/*!40000 ALTER TABLE `observacion` DISABLE KEYS */;
INSERT INTO `observacion` VALUES (1,'Carne expuesta sin refrigeración','grave','corregida','Multa de 200 Bs','2026-10-19','2026-11-02','Se instaló una vitrina refrigerada',1,6),
(2,'Balanza sin certificación vigente','moderada','pendiente','Advertencia escrita','2026-12-03',NULL,NULL,2,NULL),
(3,'Falta de higiene en utensilios de cocina','grave','corregida','Suspensión por 2 días','2026-10-26','2026-10-24','Se realizó limpieza y se capacitó al personal',3,8),
(4,'Basura acumulada junto al puesto','leve','corregida',NULL,'2026-10-30','2026-10-28','Se colocó un basurero con tapa',3,8),
(5,'Alimentos sin cubrir','moderada','pendiente','Multa de 100 Bs','2026-11-25',NULL,NULL,4,NULL),
(6,'Licencia de funcionamiento no visible','leve','corregida','Advertencia escrita','2026-11-10','2026-11-08','Se exhibió la licencia en un lugar visible',5,NULL),
(7,'Pesas sin sello de calibración','moderada','pendiente','Multa de 150 Bs','2026-12-07',NULL,NULL,7,NULL),
(8,'Piso resbaloso en el pasillo del puesto','leve','pendiente',NULL,'2026-12-01',NULL,NULL,6,NULL),
(9,'Conexión eléctrica expuesta','grave','pendiente','Suspensión hasta corregir','2026-11-30',NULL,NULL,8,NULL);
/*!40000 ALTER TABLE `observacion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `puesto`
--

DROP TABLE IF EXISTS `puesto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `puesto` (
  `idPuesto` int(11) NOT NULL AUTO_INCREMENT,
  `numeroPuesto` varchar(10) NOT NULL,
  `actividad` varchar(100) NOT NULL,
  `ubicacion` varchar(100) DEFAULT NULL,
  `horario` varchar(40) DEFAULT NULL,
  `idSector` int(11) NOT NULL,
  `idComerciante` int(11) NOT NULL,
  PRIMARY KEY (`idPuesto`),
  UNIQUE KEY `numeroPuesto` (`numeroPuesto`),
  KEY `idSector` (`idSector`),
  KEY `idComerciante` (`idComerciante`),
  CONSTRAINT `puesto_ibfk_1` FOREIGN KEY (`idSector`) REFERENCES `sector` (`idSector`),
  CONSTRAINT `puesto_ibfk_2` FOREIGN KEY (`idComerciante`) REFERENCES `comerciante` (`idComerciante`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `puesto`
--

LOCK TABLES `puesto` WRITE;
/*!40000 ALTER TABLE `puesto` DISABLE KEYS */;
INSERT INTO `puesto` VALUES 
(1,'A-01','Venta de arroz, fideo y azúcar','Pasillo central, lado norte','06:00 - 18:00',1,1),
(2,'A-02','Venta de aceites y enlatados','Pasillo central, lado sur','06:00 - 18:00',1,2),
(3,'C-01','Carnicería de res','Nave de carnes, entrada','05:30 - 15:00',2,3),
(4,'C-02','Venta de pollo y embutidos','Nave de carnes, fondo','05:30 - 15:00',2,4),
(5,'F-01','Venta de frutas de estación','Patio de frutas, fila 1','06:00 - 17:00',3,5),
(6,'F-02','Venta de verduras y hortalizas','Patio de frutas, fila 2','06:00 - 17:00',3,6),
(7,'F-03','Venta de papa y chuño','Patio de frutas, fila 3','06:00 - 17:00',3,1),
(8,'D-01','Almuerzos y sopas','Sector gastronómico, mesa 1','07:00 - 16:00',4,7),
(9,'D-02','Salteñas y jugos','Sector gastronómico, mesa 2','07:00 - 14:00',4,8),
(10,'D-03','Comida rápida','Sector gastronómico, mesa 3','10:00 - 20:00',4,7);
/*!40000 ALTER TABLE `puesto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sector`
--

DROP TABLE IF EXISTS `sector`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `sector` (
  `idSector` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(60) NOT NULL,
  `descripcion` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`idSector`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sector`
--

LOCK TABLES `sector` WRITE;
/*!40000 ALTER TABLE `sector` DISABLE KEYS */;
INSERT INTO `sector` VALUES 
(1,'Abarrotes','Venta de productos secos y envasados'),
(2,'Carnes','Carnes rojas, pollo y embutidos'),
(3,'Frutas y verduras','Productos frescos del campo'),
(4,'Comidas','Puestos de comida preparada');
/*!40000 ALTER TABLE `sector` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-07 21:45:56