from database.database import conectar
from models.producto import Producto


def guardar_producto(producto):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO productos (
            codigo_barras,
            nombre,
            precio,
            tipo_venta,
            existencia,
            activo
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        producto.codigo_barras,
        producto.nombre,
        producto.precio,
        producto.tipo_venta,
        producto.existencia,
        producto.activo
    ))

    conexion.commit()
    conexion.close()


def listar_productos():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
      SELECT
        id_producto,
        codigo_barras,
        nombre,
        precio,
        tipo_venta,
        existencia,
        activo
      FROM productos
      WHERE activo = 1
      ORDER BY nombre
    """)

    registros = cursor.fetchall()

    conexion.close()

    productos = []

    for registro in registros:
        producto = Producto(
            id_producto=registro[0],
            codigo_barras=registro[1],
            nombre=registro[2],
            precio=registro[3],
            tipo_venta=registro[4],
            existencia=registro[5],
            activo=registro[6]
        )

        productos.append(producto)

    return productos

def buscar_por_codigo(codigo_barras):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id_producto,
            codigo_barras,
            nombre,
            precio,
            tipo_venta,
            existencia,
            activo
        FROM productos
        WHERE codigo_barras = ?
          AND activo = 1
    """, (codigo_barras,))

    registro = cursor.fetchone()

    conexion.close()

    if registro is None:
        return None

    return Producto(
        id_producto=registro[0],
        codigo_barras=registro[1],
        nombre=registro[2],
        precio=registro[3],
        tipo_venta=registro[4],
        existencia=registro[5],
        activo=registro[6]
    )

def buscar_por_id(id_producto):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id_producto,
            codigo_barras,
            nombre,
            precio,
            tipo_venta,
            existencia,
            activo
        FROM productos
        WHERE id_producto = ?
          AND activo = 1
    """, (id_producto,))

    registro = cursor.fetchone()

    conexion.close()

    if registro is None:
        return None

    return Producto(
        id_producto=registro[0],
        codigo_barras=registro[1],
        nombre=registro[2],
        precio=registro[3],
        tipo_venta=registro[4],
        existencia=registro[5],
        activo=registro[6]
    )

def buscar_producto_activo_por_codigo(codigo_barras):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id_producto,
            codigo_barras,
            nombre,
            precio,
            tipo_venta,
            existencia,
            activo
        FROM productos
        WHERE codigo_barras = ?
          AND activo = 1
    """, (codigo_barras,))

    registro = cursor.fetchone()

    conexion.close()

    if registro is None:
        return None

    return Producto(
        id_producto=registro[0],
        codigo_barras=registro[1],
        nombre=registro[2],
        precio=registro[3],
        tipo_venta=registro[4],
        existencia=registro[5],
        activo=registro[6]
    )

def actualizar_producto(producto):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE productos
        SET
            codigo_barras = ?,
            nombre = ?,
            precio = ?,
            tipo_venta = ?
        WHERE id_producto = ?
    """, (
        producto.codigo_barras,
        producto.nombre,
        producto.precio,
        producto.tipo_venta,
        producto.id_producto
    ))

    conexion.commit()

    filas_modificadas = cursor.rowcount

    conexion.close()

    return filas_modificadas

def dar_de_baja(id_producto):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE productos
        SET activo = 0
        WHERE id_producto = ?
    """, (id_producto,))

    conexion.commit()

    filas_modificadas = cursor.rowcount

    conexion.close()

    return filas_modificadas

def reactivar_producto(id_producto):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE productos
        SET activo = 1
        WHERE id_producto = ?
    """, (id_producto,))

    conexion.commit()

    filas_modificadas = cursor.rowcount

    conexion.close()

    return filas_modificadas

def agregar_existencia(id_producto, cantidad):

    if cantidad <= 0:
        return 0

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE productos
        SET existencia = existencia + ?
        WHERE id_producto = ?
          AND activo = 1
    """, (cantidad, id_producto))

    conexion.commit()

    filas_modificadas = cursor.rowcount

    conexion.close()

    return filas_modificadas

def restar_existencia(id_producto, cantidad):

    if cantidad <= 0:
        return 0

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE productos
        SET existencia = existencia - ?
        WHERE id_producto = ?
          AND activo = 1
          AND existencia >= ?
    """, (cantidad, id_producto, cantidad))

    conexion.commit()

    filas_modificadas = cursor.rowcount

    conexion.close()

    return filas_modificadas

def listar_productos_inactivos():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id_producto,
            codigo_barras,
            nombre,
            precio,
            tipo_venta,
            existencia,
            activo
        FROM productos
        WHERE activo = 0
        ORDER BY nombre
    """)

    registros = cursor.fetchall()

    conexion.close()

    productos = []

    for registro in registros:

        producto = Producto(
            id_producto=registro[0],
            codigo_barras=registro[1],
            nombre=registro[2],
            precio=registro[3],
            tipo_venta=registro[4],
            existencia=registro[5],
            activo=registro[6]
        )

        productos.append(
            producto
        )

    return productos