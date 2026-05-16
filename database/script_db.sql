-- ============================================
-- Script de ejemplo para la base de datos
-- Persona 1 puede usar esto como referencia
-- ============================================

-- Tabla de productos
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(200) NOT NULL,
    categoria VARCHAR(100) NOT NULL,
    precio DECIMAL(10,2) NOT NULL,
    stock INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de clientes (opcional, para extender el proyecto)
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(200) NOT NULL,
    email VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de ventas
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER NOT NULL,
    cliente_id INTEGER,
    cantidad INTEGER NOT NULL,
    total DECIMAL(10,2) NOT NULL,
    fecha DATE NOT NULL DEFAULT (DATE('now')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (producto_id) REFERENCES productos(id),
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

-- ============================================
-- Datos de prueba
-- ============================================

INSERT INTO productos (nombre, categoria, precio, stock) VALUES
('Laptop Lenovo ThinkPad', 'Computadoras', 8500.00, 15),
('Monitor Samsung 27"', 'Monitores', 2800.00, 25),
('Teclado Mecánico Logitech', 'Periféricos', 950.00, 40),
('Mouse Inalámbrico HP', 'Periféricos', 350.00, 60),
('Auriculares Sony WH-1000', 'Audio', 3200.00, 20),
('Webcam Logitech C920', 'Periféricos', 780.00, 30),
('SSD Samsung 1TB', 'Almacenamiento', 1200.00, 35),
('Memoria RAM 16GB', 'Componentes', 650.00, 50),
('Laptop Dell XPS 13', 'Computadoras', 12000.00, 8),
('Tablet iPad Air', 'Tablets', 7500.00, 12),
('Impresora HP LaserJet', 'Impresoras', 3500.00, 10),
('Cable HDMI 2m', 'Accesorios', 120.00, 100),
('Hub USB-C', 'Accesorios', 450.00, 45),
('Disco Duro Externo 2TB', 'Almacenamiento', 980.00, 22),
('Silla Gamer Corsair', 'Mobiliario', 4500.00, 5);

-- Ventas del mes actual (ajustar fechas según necesidad)
INSERT INTO ventas (producto_id, cantidad, total, fecha) VALUES
(1, 3, 25500.00, date('now', '-1 day')),
(1, 2, 17000.00, date('now', '-3 days')),
(2, 5, 14000.00, date('now', '-2 days')),
(3, 8, 7600.00, date('now', '-1 day')),
(4, 12, 4200.00, date('now', '-5 days')),
(5, 2, 6400.00, date('now', '-4 days')),
(6, 4, 3120.00, date('now', '-6 days')),
(7, 6, 7200.00, date('now', '-3 days')),
(8, 10, 6500.00, date('now', '-2 days')),
(9, 1, 12000.00, date('now', '-7 days')),
(10, 3, 22500.00, date('now', '-1 day')),
(11, 2, 7000.00, date('now', '-8 days')),
(12, 20, 2400.00, date('now', '-4 days')),
(13, 7, 3150.00, date('now', '-5 days')),
(14, 3, 2940.00, date('now', '-6 days')),
(15, 1, 4500.00, date('now', '-2 days')),
(3, 5, 4750.00, date('now')),
(4, 8, 2800.00, date('now')),
(1, 4, 34000.00, date('now', '-10 days')),
(7, 3, 3600.00, date('now', '-12 days'));
