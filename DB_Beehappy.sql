-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------
-- -----------------------------------------------------
-- Schema beehappy_db
-- -----------------------------------------------------

-- -----------------------------------------------------
-- Schema beehappy_db
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `beehappy_db` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci ;
USE `beehappy_db` ;

-- -----------------------------------------------------
-- Table `beehappy_db`.`usuarios`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`usuarios` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario` VARCHAR(40) NOT NULL,
  `contrasena` VARCHAR(500) NOT NULL,
  `nombres` VARCHAR(200) NOT NULL,
  `apellidos` VARCHAR(200) NOT NULL,
  `correo_electronico` VARCHAR(200) NOT NULL,
  `rol` ENUM('administrador', 'apicultor', 'tecnico') NOT NULL,
  `fecha_registro` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  `verificacion_dos_pasos` TINYINT(1) NOT NULL DEFAULT '0',
  `estado` ENUM('activo', 'inactivo') NULL DEFAULT 'activo',
  PRIMARY KEY (`id`),
  UNIQUE INDEX `usuario_UNIQUE` (`usuario` ASC) VISIBLE,
  UNIQUE INDEX `correo_electronico_UNIQUE` (`correo_electronico` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`colmenas`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`colmenas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `identificador` VARCHAR(50) NOT NULL,
  `nombre` VARCHAR(200) NOT NULL,
  `area_ubicacion` VARCHAR(300) NOT NULL,
  `tipo_colmena` ENUM('Langstroth', 'Warre', 'Top-bar', 'Otro') NOT NULL,
  `estado` ENUM('activo', 'inactivo', 'mantenimiento') NULL DEFAULT 'activo',
  `fecha_registro` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  `fecha_actualizacion` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `mac_raspberry` VARCHAR(17) NOT NULL,
  `id_usuario` INT NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `mac_raspberry_UNIQUE` (`mac_raspberry` ASC) VISIBLE,
  INDEX `fk_colmena_usuario` (`id_usuario` ASC) VISIBLE,
  CONSTRAINT `fk_colmena_usuario`
    FOREIGN KEY (`id_usuario`)
    REFERENCES `beehappy_db`.`usuarios` (`id`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`alertas`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`alertas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `valor_actual` DECIMAL(10,3) NULL DEFAULT NULL,
  `mensaje` TEXT NOT NULL,
  `estado` ENUM('activa', 'resuelta', 'completada') NULL DEFAULT 'activa',
  `prioridad` ENUM('baja', 'media', 'alta', 'critica') NULL DEFAULT 'media',
  `fecha_generacion` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  `fecha_completada` TIMESTAMP NULL DEFAULT NULL,
  `mac_raspberry` VARCHAR(17) NULL DEFAULT NULL,
  `nombre_sensor` VARCHAR(50) NULL DEFAULT NULL,
  `id_usuario` INT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_estado` (`estado` ASC) VISIBLE,
  INDEX `fk_alerta_usuario` (`id_usuario` ASC) VISIBLE,
  INDEX `fk_alerta_colmena` (`mac_raspberry` ASC) VISIBLE,
  CONSTRAINT `fk_alerta_colmena`
    FOREIGN KEY (`mac_raspberry`)
    REFERENCES `beehappy_db`.`colmenas` (`mac_raspberry`)
    ON DELETE CASCADE,
  CONSTRAINT `fk_alerta_usuario`
    FOREIGN KEY (`id_usuario`)
    REFERENCES `beehappy_db`.`usuarios` (`id`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`calibracion`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`calibracion` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `id_colmena` INT NOT NULL,
  `id_sensor` INT NOT NULL,
  `valor_minimo` DECIMAL(10,3) NOT NULL,
  `valor_maximo` DECIMAL(10,3) NOT NULL,
  `factor_calibracion` DECIMAL(10,6) NULL DEFAULT '1.000000',
  `offset_calibracion` DECIMAL(10,3) NULL DEFAULT '0.000',
  `fecha_calibracion` DATETIME NOT NULL,
  `mac_raspberry` VARCHAR(17) NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `unique_colmena_sensor` (`id_colmena` ASC, `id_sensor` ASC) VISIBLE,
  INDEX `fk_calibracion_mac` (`mac_raspberry` ASC) VISIBLE,
  CONSTRAINT `fk_calibracion_colmena`
    FOREIGN KEY (`id_colmena`)
    REFERENCES `beehappy_db`.`colmenas` (`id`)
    ON DELETE CASCADE,
  CONSTRAINT `fk_calibracion_mac`
    FOREIGN KEY (`mac_raspberry`)
    REFERENCES `beehappy_db`.`colmenas` (`mac_raspberry`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`tipos_sensores`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`tipos_sensores` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(50) NOT NULL,
  `descripcion` TEXT NULL DEFAULT NULL,
  `unidad_medida` VARCHAR(20) NULL DEFAULT NULL,
  `tipo_dato` ENUM('decimal', 'entero', 'booleano') NULL DEFAULT 'decimal',
  PRIMARY KEY (`id`),
  UNIQUE INDEX `nombre_UNIQUE` (`nombre` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`colmena_sensores`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`colmena_sensores` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `id_colmena` INT NOT NULL,
  `fecha_asignacion` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  `estado` ENUM('activo', 'inactivo') NULL DEFAULT 'activo',
  `nombre_sensor` VARCHAR(50) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `unique_colmena_sensor_activo` (`id_colmena` ASC, `nombre_sensor` ASC, `estado` ASC) VISIBLE,
  INDEX `fk_sensor` (`nombre_sensor` ASC) VISIBLE,
  CONSTRAINT `fk_colmena`
    FOREIGN KEY (`id_colmena`)
    REFERENCES `beehappy_db`.`colmenas` (`id`)
    ON DELETE CASCADE,
  CONSTRAINT `fk_sensor`
    FOREIGN KEY (`nombre_sensor`)
    REFERENCES `beehappy_db`.`tipos_sensores` (`nombre`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`estadisticas_ano`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`estadisticas_ano` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `mac_raspberry` VARCHAR(17) NOT NULL,
  `id_sensor` INT NOT NULL,
  `ano` YEAR NOT NULL,
  `fecha_inicio` DATE NOT NULL,
  `fecha_fin` DATE NOT NULL,
  `valor_minimo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_maximo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_promedio` DECIMAL(10,3) NULL DEFAULT NULL,
  `cantidad_lecturas` INT NULL DEFAULT '0',
  `fecha_calculo` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `unique_mac_sensor_ano` (`mac_raspberry` ASC, `id_sensor` ASC, `ano` ASC) VISIBLE,
  CONSTRAINT `fk_estadistica_ano_colmena`
    FOREIGN KEY (`mac_raspberry`)
    REFERENCES `beehappy_db`.`colmenas` (`mac_raspberry`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`estadisticas_dia`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`estadisticas_dia` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `mac_raspberry` VARCHAR(17) NOT NULL,
  `id_sensor` INT NOT NULL,
  `fecha` DATE NOT NULL,
  `valor_minimo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_maximo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_promedio` DECIMAL(10,3) NULL DEFAULT NULL,
  `cantidad_lecturas` INT NULL DEFAULT '0',
  `fecha_calculo` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `unique_mac_sensor_fecha` (`mac_raspberry` ASC, `id_sensor` ASC, `fecha` ASC) VISIBLE,
  CONSTRAINT `fk_estadistica_dia_colmena`
    FOREIGN KEY (`mac_raspberry`)
    REFERENCES `beehappy_db`.`colmenas` (`mac_raspberry`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`estadisticas_mes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`estadisticas_mes` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `mac_raspberry` VARCHAR(17) NOT NULL,
  `id_sensor` INT NOT NULL,
  `ano_mes` VARCHAR(7) NOT NULL,
  `fecha_inicio` DATE NOT NULL,
  `fecha_fin` DATE NOT NULL,
  `valor_minimo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_maximo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_promedio` DECIMAL(10,3) NULL DEFAULT NULL,
  `cantidad_lecturas` INT NULL DEFAULT '0',
  `fecha_calculo` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `unique_mac_sensor_mes` (`mac_raspberry` ASC, `id_sensor` ASC, `ano_mes` ASC) VISIBLE,
  CONSTRAINT `fk_estadistica_mes_colmena`
    FOREIGN KEY (`mac_raspberry`)
    REFERENCES `beehappy_db`.`colmenas` (`mac_raspberry`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`estadisticas_semana`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`estadisticas_semana` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `mac_raspberry` VARCHAR(17) NOT NULL,
  `id_sensor` INT NOT NULL,
  `ano_semana` VARCHAR(8) NOT NULL,
  `fecha_inicio` DATE NOT NULL,
  `fecha_fin` DATE NOT NULL,
  `valor_minimo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_maximo` DECIMAL(10,3) NULL DEFAULT NULL,
  `valor_promedio` DECIMAL(10,3) NULL DEFAULT NULL,
  `cantidad_lecturas` INT NULL DEFAULT '0',
  `fecha_calculo` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `unique_mac_sensor_semana` (`mac_raspberry` ASC, `id_sensor` ASC, `ano_semana` ASC) VISIBLE,
  CONSTRAINT `fk_estadistica_semana_colmena`
    FOREIGN KEY (`mac_raspberry`)
    REFERENCES `beehappy_db`.`colmenas` (`mac_raspberry`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`lecturas_tiempo_real`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`lecturas_tiempo_real` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `mac_raspberry` VARCHAR(17) NOT NULL,
  `nombre_sensor` VARCHAR(50) NULL DEFAULT NULL,
  `valor` DECIMAL(10,3) NOT NULL,
  `timestamp_lectura` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  `alerta_procesada` TINYINT(1) NOT NULL DEFAULT '0',
  `estado_lectura` ENUM('activa', 'inactiva') NULL DEFAULT 'activa',
  PRIMARY KEY (`id`),
  INDEX `idx_mac_timestamp` (`mac_raspberry` ASC, `timestamp_lectura` ASC) VISIBLE,
  INDEX `fk_lectura_sensor` (`nombre_sensor` ASC) VISIBLE,
  CONSTRAINT `fk_lectura_colmena`
    FOREIGN KEY (`mac_raspberry`)
    REFERENCES `beehappy_db`.`colmenas` (`mac_raspberry`)
    ON DELETE CASCADE,
  CONSTRAINT `fk_lectura_sensor`
    FOREIGN KEY (`nombre_sensor`)
    REFERENCES `beehappy_db`.`tipos_sensores` (`nombre`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `beehappy_db`.`verification_codes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beehappy_db`.`verification_codes` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `correo_electronico` VARCHAR(255) NULL DEFAULT NULL,
  `codigo` VARCHAR(12) NULL DEFAULT NULL,
  `fecha_expiracion` VARCHAR(255) NULL DEFAULT NULL,
  `tipo` VARCHAR(20) NOT NULL,
  PRIMARY KEY (`id`))
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;

USE `beehappy_db` ;

-- -----------------------------------------------------
-- procedure sp_crear_alerta
-- -----------------------------------------------------

DELIMITER $$
USE `beehappy_db`$$
CREATE DEFINER=`rodrigo`@`localhost` PROCEDURE `sp_crear_alerta`(
  IN p_mac VARCHAR(17),
  IN p_sensor VARCHAR(50),
  IN p_usuario INT,
  IN p_mensaje TEXT,
  IN p_prioridad ENUM('baja','media','alta','critica')
)
BEGIN
  INSERT INTO alertas (mac_raspberry, nombre_sensor, id_usuario, mensaje, prioridad)
  VALUES (p_mac, p_sensor, p_usuario, p_mensaje, p_prioridad);
END$$

DELIMITER ;

-- -----------------------------------------------------
-- procedure sp_crear_colmena
-- -----------------------------------------------------

DELIMITER $$
USE `beehappy_db`$$
CREATE DEFINER=`rodrigo`@`localhost` PROCEDURE `sp_crear_colmena`(
  IN p_nombre VARCHAR(200),
  IN p_area VARCHAR(300),
  IN p_tipo ENUM('Langstroth','Warre','Top-bar','Otro'),
  IN p_mac VARCHAR(17),
  IN p_usuario INT
)
BEGIN
  INSERT INTO colmenas (identificador, nombre, area_ubicacion, tipo_colmena, mac_raspberry, id_usuario)
  VALUES (UUID(), p_nombre, p_area, p_tipo, p_mac, p_usuario);
END$$

DELIMITER ;

-- -----------------------------------------------------
-- procedure sp_crear_usuario
-- -----------------------------------------------------

DELIMITER $$
USE `beehappy_db`$$
CREATE DEFINER=`rodrigo`@`localhost` PROCEDURE `sp_crear_usuario`(
  IN p_usuario VARCHAR(40),
  IN p_contrasena VARCHAR(500),
  IN p_nombres VARCHAR(200),
  IN p_apellidos VARCHAR(200),
  IN p_correo VARCHAR(200),
  IN p_rol ENUM('administrador','apicultor','tecnico')
)
BEGIN
  INSERT INTO usuarios (usuario, contrasena, nombres, apellidos, correo_electronico, rol)
  VALUES (p_usuario, p_contrasena, p_nombres, p_apellidos, p_correo, p_rol);
END$$

DELIMITER ;

-- -----------------------------------------------------
-- procedure sp_insertar_lectura
-- -----------------------------------------------------

DELIMITER $$
USE `beehappy_db`$$
CREATE DEFINER=`rodrigo`@`localhost` PROCEDURE `sp_insertar_lectura`(
  IN p_mac VARCHAR(17),
  IN p_sensor VARCHAR(50),
  IN p_valor DECIMAL(10,3)
)
BEGIN
  INSERT INTO lecturas_tiempo_real (mac_raspberry, nombre_sensor, valor)
  VALUES (p_mac, p_sensor, p_valor);
END$$

DELIMITER ;

-- -----------------------------------------------------
-- procedure sp_obtener_lecturas
-- -----------------------------------------------------

DELIMITER $$
USE `beehappy_db`$$
CREATE DEFINER=`rodrigo`@`localhost` PROCEDURE `sp_obtener_lecturas`(IN p_mac VARCHAR(17), IN p_limite INT)
BEGIN
  SELECT nombre_sensor, valor, timestamp_lectura
  FROM lecturas_tiempo_real
  WHERE mac_raspberry = p_mac
  ORDER BY timestamp_lectura DESC
  LIMIT p_limite;
END$$

DELIMITER ;

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
