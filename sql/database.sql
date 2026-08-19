CREATE DATABASE cloudready_ops;

USE cloudready_ops;

CREATE TABLE Empleados (
    id INT PRIMARY KEY,
    nombre VARCHAR(50)
);

INSERT INTO Empleados (id, nombre)
VALUES (1, 'Administrador');