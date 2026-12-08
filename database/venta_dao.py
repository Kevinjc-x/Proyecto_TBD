from database.database import conectar


def obtener_siguiente_numero_venta(fecha):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT MAX(numero_venta)
        FROM ventas
        WHERE fecha = ?
    """, (fecha,))

    resultado = cursor.fetchone()

    conexion.close()

    if resultado[0] is None:
        return 1

    return resultado[0] + 1


def registrar_venta(venta, detalles, id_usuario=None):

    conexion = conectar()
    cursor = conexion.cursor()

    try:

        # -----------------------------------------
        # 1. Registrar encabezado de la venta
        # -----------------------------------------

        cursor.execute("""
            INSERT INTO ventas (
                numero_venta,
                fecha,
                hora,
                total,
                pago,
                cambio,
                id_usuario
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            venta.numero_venta,
            venta.fecha,
            venta.hora,
            float(venta.total),
            float(venta.pago),
            float(venta.cambio),
            id_usuario
        ))

        id_venta = cursor.lastrowid

        # -----------------------------------------
        # 2. Registrar cada producto vendido
        #    y descontarlo del inventario
        # -----------------------------------------

        for detalle in detalles:

            cantidad = float(detalle.cantidad)
            precio_unitario = float(detalle.precio_unitario)
            subtotal = float(detalle.subtotal)

            cursor.execute("""
                UPDATE productos
                SET existencia = existencia - ?
                WHERE id_producto = ?
                  AND activo = 1
                  AND existencia >= ?
            """, (
                cantidad,
                detalle.id_producto,
                cantidad
            ))

            if cursor.rowcount == 0:

                raise ValueError(
                    f"No hay existencia suficiente "
                    f"para: {detalle.nombre}"
                )

            cursor.execute("""
                INSERT INTO detalle_ventas (
                    id_venta,
                    id_producto,
                    cantidad,
                    precio_unitario,
                    subtotal
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                id_venta,
                detalle.id_producto,
                cantidad,
                precio_unitario,
                subtotal
            ))

        # -----------------------------------------
        # 3. Confirmar TODA la operación
        # -----------------------------------------

        conexion.commit()

        return id_venta

    except Exception:

        conexion.rollback()

        raise

    finally:

        conexion.close()


def obtener_ventas_por_fecha(fecha):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            v.id_venta,
            v.numero_venta,
            v.fecha,
            v.hora,
            v.total,
            v.pago,
            v.cambio,
            COALESCE(u.nombre_completo, 'Sin registro') AS cajero
        FROM ventas v
        LEFT JOIN usuarios u ON v.id_usuario = u.id_usuario
        WHERE v.fecha = ?
        ORDER BY v.id_venta ASC
    """, (fecha,))

    filas = cursor.fetchall()

    conexion.close()

    ventas = []

    for fila in filas:

        venta = {
            "id_venta": fila[0],
            "numero_venta": fila[1],
            "fecha": fila[2],
            "hora": fila[3],
            "total": fila[4],
            "pago": fila[5],
            "cambio": fila[6],
            "cajero": fila[7]
        }

        ventas.append(venta)

    return ventas


def obtener_detalles_venta(id_venta):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            dv.id_detalle,
            dv.id_venta,
            dv.id_producto,
            p.nombre,
            dv.cantidad,
            dv.precio_unitario,
            dv.subtotal
        FROM detalle_ventas dv
        INNER JOIN productos p
            ON dv.id_producto = p.id_producto
        WHERE dv.id_venta = ?
        ORDER BY dv.id_detalle ASC
    """, (id_venta,))

    filas = cursor.fetchall()

    conexion.close()

    detalles = []

    for fila in filas:

        detalle = {
            "id_detalle": fila[0],
            "id_venta": fila[1],
            "id_producto": fila[2],
            "nombre": fila[3],
            "cantidad": fila[4],
            "precio_unitario": fila[5],
            "subtotal": fila[6]
        }

        detalles.append(detalle)

    return detalles


def obtener_venta_por_id(id_venta):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id_venta,
            numero_venta,
            fecha,
            hora,
            total,
            pago,
            cambio,
            id_usuario
        FROM ventas
        WHERE id_venta = ?
    """, (id_venta,))

    fila = cursor.fetchone()

    conexion.close()

    if fila is None:
        return None

    return {
        "id_venta": fila[0],
        "numero_venta": fila[1],
        "fecha": fila[2],
        "hora": fila[3],
        "total": fila[4],
        "pago": fila[5],
        "cambio": fila[6],
        "id_usuario": fila[7]
    }


def obtener_resumen_dia(fecha):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            p.nombre,
            SUM(dv.cantidad) AS cantidad_vendida
        FROM detalle_ventas dv
        INNER JOIN ventas v
            ON dv.id_venta = v.id_venta
        INNER JOIN productos p
            ON dv.id_producto = p.id_producto
        WHERE v.fecha = ?
        GROUP BY dv.id_producto, p.nombre
        ORDER BY p.nombre ASC
    """, (fecha,))

    filas = cursor.fetchall()

    resumen = []

    for fila in filas:

        resumen.append({
            "nombre": fila[0],
            "cantidad": fila[1]
        })

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(total), 0),
            COALESCE(calcular_iva(COALESCE(SUM(total), 0)), 0)
        FROM ventas
        WHERE fecha = ?
    """, (fecha,))

    resultado = cursor.fetchone()

    conexion.close()

    return {
        "numero_ventas": resultado[0],
        "total_vendido": resultado[1],
        "iva_estimado": resultado[2],
        "productos": resumen
    }