import sqlite3
from datetime import datetime


def _calcular_iva(monto, tasa=0.16):
    try:
        m = float(monto)
        t = float(tasa)
        if m < 0 or t < 0:
            return 0.0
        return round(m * t, 2)
    except (TypeError, ValueError):
        return 0.0


def _clasificar_stock(existencia, minimo=5):
    try:
        ex = float(existencia)
        mn = float(minimo)
        if ex <= 0:
            return "AGOTADO"
        if ex <= mn:
            return "BAJO"
        return "OK"
    except (TypeError, ValueError):
        return "DESCONOCIDO"


def registrar_funciones_sqlite(conexion):
    """Registra funciones programadas utilizables directamente en consultas SQLite."""
    conexion.create_function("calcular_iva", 1, lambda monto: _calcular_iva(monto, 0.16))
    conexion.create_function("calcular_iva_tasa", 2, _calcular_iva)
    conexion.create_function("clasificar_stock", 1, lambda ex: _clasificar_stock(ex, 5))
    conexion.create_function("clasificar_stock_min", 2, _clasificar_stock)


def conectar():
    conexion = sqlite3.connect("tienda.db")
    conexion.execute("PRAGMA foreign_keys = ON;")
    registrar_funciones_sqlite(conexion)
    return conexion


def crear_tablas():
    conexion = conectar()
    cursor = conexion.cursor()

    # 1. Roles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roles (
            id_rol INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_rol TEXT NOT NULL UNIQUE,
            descripcion TEXT NOT NULL
        )
    """)

    # 2. Usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_usuario TEXT NOT NULL UNIQUE,
            nombre_completo TEXT NOT NULL,
            pin TEXT NOT NULL,
            id_rol INTEGER NOT NULL,
            activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1)),
            FOREIGN KEY (id_rol) REFERENCES roles(id_rol)
        )
    """)

    # 3. Productos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id_producto INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_barras TEXT NOT NULL UNIQUE,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL CHECK (precio > 0),
            tipo_venta TEXT NOT NULL CHECK (tipo_venta IN ('pieza', 'peso', 'PIEZA', 'PESO')),
            existencia REAL NOT NULL DEFAULT 0 CHECK (existencia >= 0),
            activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1))
        )
    """)

    # 4. Ventas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id_venta INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_venta INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            total REAL NOT NULL CHECK (total >= 0),
            pago REAL NOT NULL CHECK (pago >= 0),
            cambio REAL NOT NULL CHECK (cambio >= 0),
            id_usuario INTEGER,
            UNIQUE(fecha, numero_venta),
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
        )
    """)

    # 5. Detalle de ventas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
            id_venta INTEGER NOT NULL,
            id_producto INTEGER NOT NULL,
            cantidad REAL NOT NULL CHECK (cantidad > 0),
            precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0),
            subtotal REAL NOT NULL CHECK (subtotal >= 0),
            FOREIGN KEY (id_venta) REFERENCES ventas(id_venta),
            FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
        )
    """)

    # 6. Auditoría de productos (alimentada por disparadores)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS auditoria_productos (
            id_auditoria INTEGER PRIMARY KEY AUTOINCREMENT,
            id_producto INTEGER NOT NULL,
            accion TEXT NOT NULL,
            campo_modificado TEXT NOT NULL,
            valor_anterior TEXT,
            valor_nuevo TEXT,
            fecha_hora TEXT NOT NULL,
            FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
        )
    """)

    # -------------------------------------------------
    # DISPARADORES (TRIGGERS)
    # -------------------------------------------------

    # Trigger 1: Cambios en precio, existencia o estado activo de un producto
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS trg_auditar_update_producto
        AFTER UPDATE ON productos
        WHEN OLD.precio != NEW.precio
          OR OLD.existencia != NEW.existencia
          OR OLD.activo != NEW.activo
        BEGIN
            INSERT INTO auditoria_productos (
                id_producto,
                accion,
                campo_modificado,
                valor_anterior,
                valor_nuevo,
                fecha_hora
            )
            VALUES (
                NEW.id_producto,
                'UPDATE',
                CASE
                    WHEN OLD.precio != NEW.precio THEN 'precio'
                    WHEN OLD.existencia != NEW.existencia THEN 'existencia'
                    ELSE 'activo'
                END,
                CASE
                    WHEN OLD.precio != NEW.precio THEN CAST(OLD.precio AS TEXT)
                    WHEN OLD.existencia != NEW.existencia THEN CAST(OLD.existencia AS TEXT)
                    ELSE CAST(OLD.activo AS TEXT)
                END,
                CASE
                    WHEN OLD.precio != NEW.precio THEN CAST(NEW.precio AS TEXT)
                    WHEN OLD.existencia != NEW.existencia THEN CAST(NEW.existencia AS TEXT)
                    ELSE CAST(NEW.activo AS TEXT)
                END,
                datetime('now', 'localtime')
            );
        END;
    """)

    # Trigger 2: Inserción de nuevos productos
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS trg_auditar_insert_producto
        AFTER INSERT ON productos
        BEGIN
            INSERT INTO auditoria_productos (
                id_producto,
                accion,
                campo_modificado,
                valor_anterior,
                valor_nuevo,
                fecha_hora
            )
            VALUES (
                NEW.id_producto,
                'INSERT',
                'existencia_inicial',
                NULL,
                CAST(NEW.existencia AS TEXT),
                datetime('now', 'localtime')
            );
        END;
    """)

    # -------------------------------------------------
    # ROLES Y USUARIOS
    # -------------------------------------------------
    roles_iniciales = [
        ("Administrador", "Acceso completo a ventas, inventario, historial y usuarios."),
        ("Cajero", "Puede realizar ventas y consultar productos e historial."),
        ("Almacenista", "Puede gestionar productos, existencias, altas y bajas."),
        ("Consultor", "Solo lectura: consulta productos e historial de ventas.")
    ]

    for nombre_rol, descripcion in roles_iniciales:
        cursor.execute("""
            INSERT OR IGNORE INTO roles (nombre_rol, descripcion)
            VALUES (?, ?)
        """, (nombre_rol, descripcion))

    cursor.execute("SELECT id_rol, nombre_rol FROM roles")
    mapa_roles = {fila[1]: fila[0] for fila in cursor.fetchall()}

    usuarios_iniciales = [
        ("daniel", "Daniel", "1234", mapa_roles["Administrador"], 1),
        ("veneranda", "Veneranda", "1234", mapa_roles["Administrador"], 1),
        ("luis", "Luis", "1234", mapa_roles["Cajero"], 1),
        ("maria", "María", "1234", mapa_roles["Cajero"], 1),
        ("victor", "Víctor", "1234", mapa_roles["Almacenista"], 1),
        ("marco", "Marco", "1234", mapa_roles["Consultor"], 1),
    ]

    for usuario in usuarios_iniciales:
        cursor.execute("""
            INSERT OR IGNORE INTO usuarios (
                nombre_usuario, nombre_completo, pin, id_rol, activo
            )
            VALUES (?, ?, ?, ?, ?)
        """, usuario)

    conexion.commit()
    conexion.close()