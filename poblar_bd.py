import random
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

from database.database import conectar, crear_tablas


MIN_REGISTROS = 500
TOTAL_PRODUCTOS = 520


def _redondear_2(valor):
    return float(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _contar_filas(cursor, tabla):
    cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
    return cursor.fetchone()[0]


def generar_catalogo_productos(total=TOTAL_PRODUCTOS):
    """
    Genera productos variados con marca y presentación.
    Solo productos a granel/peso usan 'peso'; el resto usa 'pieza'.
    """
    # (producto_base, marcas, presentaciones, tipo_venta, rango_precio)
    catalogo_base = [
        # --- Productos a granel / por peso ---
        ("Azúcar estándar", ["Zucaritas", "Zulka", "Domino", "La Morena", "Sahuayo"], ["500 g", "1 kg", "2 kg", "5 kg"], "peso", (14.0, 115.0)),
        ("Azúcar refinada", ["Zulka", "Domino", "La Morena", "Great Value"], ["500 g", "1 kg", "2 kg"], "peso", (16.0, 62.0)),
        ("Sal de mesa", ["La Fina", "Sal Sol", "Cisne", "Great Value"], ["500 g", "1 kg", "2 kg"], "peso", (9.0, 32.0)),
        ("Arroz súper extra", ["Verde Valle", "Schettino", "SOS", "La Merced", "Great Value"], ["500 g", "1 kg", "2 kg"], "peso", (15.0, 68.0)),
        ("Frijol negro", ["Verde Valle", "Schettino", "La Sierra", "Great Value"], ["500 g", "1 kg", "2 kg"], "peso", (18.0, 85.0)),
        ("Frijol pinto", ["Verde Valle", "Schettino", "La Sierra", "Great Value"], ["500 g", "1 kg", "2 kg"], "peso", (18.0, 82.0)),
        ("Harina de trigo", ["Selecta", "Tres Estrellas", "Morixe", "Great Value"], ["500 g", "1 kg", "2 kg"], "peso", (13.0, 52.0)),
        ("Hojuelas de avena", ["Granvita", "Quaker", "Verde Valle", "Great Value"], ["400 g", "800 g", "1 kg"], "peso", (16.0, 58.0)),
        ("Lenteja", ["Verde Valle", "Schettino", "La Merced", "Great Value"], ["500 g", "1 kg"], "peso", (20.0, 55.0)),
        ("Garbanzo", ["Verde Valle", "Schettino", "La Merced", "Great Value"], ["500 g", "1 kg"], "peso", (22.0, 60.0)),

        # --- Todo lo demás por pieza ---
        ("Jugo de mango", ["Boing", "Del Valle", "Jumex", "Lala"], ["250 ml", "500 ml", "1 L"], "pieza", (11.0, 34.0)),
        ("Jugo de manzana", ["Boing", "Del Valle", "Jumex", "Gerber"], ["250 ml", "500 ml", "1 L"], "pieza", (11.0, 34.0)),
        ("Jugo de durazno", ["Boing", "Del Valle", "Jumex", "Bida"], ["250 ml", "500 ml", "1 L"], "pieza", (11.0, 33.0)),
        ("Néctar de guayaba", ["Boing", "Del Valle", "Jumex"], ["250 ml", "500 ml", "1 L"], "pieza", (11.0, 33.0)),
        ("Refresco de cola", ["Coca-Cola", "Pepsi", "Big Cola", "Red Cola"], ["355 ml", "600 ml", "1.5 L", "2.5 L", "3 L"], "pieza", (12.0, 48.0)),
        ("Refresco de naranja", ["Fanta", "Mirinda", "Jarritos", "Big Cola"], ["355 ml", "600 ml", "2 L"], "pieza", (11.0, 36.0)),
        ("Refresco de limón", ["Sprite", "7Up", "Squirt", "Peñafiel"], ["355 ml", "600 ml", "2 L"], "pieza", (11.0, 36.0)),
        ("Agua purificada", ["Ciel", "Bonafont", "Epura", "Electropura"], ["600 ml", "1 L", "1.5 L", "4 L"], "pieza", (8.0, 28.0)),
        ("Leche entera", ["Lala", "Alpura", "Santa Clara", "Nutri"], ["1 L", "1.5 L", "1.8 L"], "pieza", (21.0, 46.0)),
        ("Leche deslactosada", ["Lala", "Alpura", "Santa Clara", "San Marcos"], ["1 L", "1.5 L"], "pieza", (23.0, 48.0)),
        ("Galletas Emperador", ["Gamesa", "Marinela"], ["91 g", "273 g"], "pieza", (14.0, 32.0)),
        ("Galletas Marías", ["Gamesa", "Marinela", "Cuétara"], ["170 g", "340 g", "510 g"], "pieza", (12.0, 38.0)),
        ("Galletas Chokis", ["Gamesa", "Marinela"], ["76 g", "152 g", "300 g"], "pieza", (14.0, 42.0)),
        ("Pan dulce / pastelito", ["Marinela", "Bimbo", "Tía Rosa", "Wonder"], ["1 pieza", "2 piezas", "4 piezas", "6 piezas"], "pieza", (10.0, 45.0)),
        ("Pan de caja blanco", ["Bimbo", "Wonder", "Tía Rosa", "Great Value"], ["Chico", "Grande", "Familiar"], "pieza", (34.0, 58.0)),
        ("Huevo blanco", ["San Juan", "Bachoco", "El Calvario"], ["6 piezas", "12 piezas", "18 piezas", "30 piezas"], "pieza", (22.0, 88.0)),
        ("Atún en agua", ["Tuny", "Dolores", "Marina Azul", "Herdez"], ["140 g", "295 g"], "pieza", (19.0, 42.0)),
        ("Atún en aceite", ["Tuny", "Dolores", "Marina Azul", "Nair"], ["140 g", "295 g"], "pieza", (19.0, 42.0)),
        ("Sopa de pasta", ["La Moderna", "Barilla", "Knorr", "Great Value"], ["200 g", "500 g"], "pieza", (8.5, 24.0)),
        ("Puré de tomate", ["La Costeña", "Del Fuerte", "Herdez", "Clemente Jacques"], ["210 g", "420 g", "800 g"], "pieza", (10.0, 32.0)),
        ("Chiles jalapeños", ["La Costeña", "Clemente Jacques", "San Marcos", "Herdez"], ["220 g", "380 g", "780 g"], "pieza", (13.0, 38.0)),
        ("Mayonesa", ["McCormick", "Hellmann's", "Kraft", "Great Value"], ["190 g", "390 g", "780 g"], "pieza", (24.0, 79.0)),
        ("Café soluble", ["Nescafé", "Legal", "Oro", "Internacional"], ["50 g", "100 g", "170 g"], "pieza", (28.0, 115.0)),
        ("Cereal de maíz", ["Kellogg's", "Maizoro", "Choco Krispis", "Great Value"], ["250 g", "500 g", "660 g"], "pieza", (29.0, 76.0)),
        ("Jabón de tocador", ["Palmolive", "Dove", "Zest", "Escudo", "Camay"], ["1 pieza", "Paquete 3 pzas"], "pieza", (14.0, 56.0)),
        ("Detergente en polvo", ["Ariel", "Roma", "Foca", "Mas Color", "Ace"], ["500 g", "900 g", "1 kg"], "pieza", (22.0, 64.0)),
        ("Papel higiénico", ["Pétalo", "Regio", "Vogue", "Charmin"], ["Rollo individual", "Paquete 4 rollos", "Paquete 12 rollos"], "pieza", (9.5, 89.0)),
        ("Chocolate en barra", ["Abuelita", "Carlos V", "Ibarra", "Hershey's"], ["1 pieza", "6 tabletas"], "pieza", (11.0, 74.0)),
        ("Gelatina en polvo", ["D'Gari", "Pronto", "Jell-O"], ["120 g", "170 g"], "pieza", (11.5, 19.0)),
        ("Aceite comestible", ["Capullo", "1-2-3", "Nutrioli", "Patrona"], ["500 ml", "850 ml", "946 ml", "1 L"], "pieza", (28.0, 62.0)),
    ]

    productos = []
    contador_codigo = 1

    # Primero generamos combinaciones únicas reales
    for prod_base, marcas, presentaciones, tipo_venta, (p_min, p_max) in catalogo_base:
        for marca in marcas:
            for pres in presentaciones:
                if len(productos) >= total:
                    break
                nombre = f"{prod_base} {marca} {pres}"
                precio = _redondear_2(random.uniform(p_min, p_max))
                existencia = (
                    _redondear_2(random.uniform(12.0, 80.0))
                    if tipo_venta == "peso"
                    else float(random.randint(8, 120))
                )
                codigo = f"750{contador_codigo:09d}"
                contador_codigo += 1
                productos.append((codigo, nombre, precio, tipo_venta, existencia, 1))
            if len(productos) >= total:
                break
        if len(productos) >= total:
            break

    # Si faltan para llegar al total solicitado, añadimos variantes de lote/edición sin repetir nombre exacto
    lote = 1
    idx = 0
    while len(productos) < total:
        prod_base, marcas, presentaciones, tipo_venta, (p_min, p_max) = catalogo_base[idx % len(catalogo_base)]
        marca = marcas[idx % len(marcas)]
        pres = presentaciones[idx % len(presentaciones)]
        nombre = f"{prod_base} {marca} {pres} (Lote {lote})"
        precio = _redondear_2(random.uniform(p_min, p_max))
        existencia = (
            _redondear_2(random.uniform(12.0, 80.0))
            if tipo_venta == "peso"
            else float(random.randint(8, 120))
        )
        codigo = f"750{contador_codigo:09d}"
        contador_codigo += 1
        productos.append((codigo, nombre, precio, tipo_venta, existencia, 1))
        idx += 1
        if idx % len(catalogo_base) == 0:
            lote += 1

    return productos


def poblar_base_datos(min_por_tabla=MIN_REGISTROS):
    crear_tablas()
    conexion = conectar()
    cursor = conexion.cursor()

    try:
        # 1. ROLES
        actual_roles = _contar_filas(cursor, "roles")
        if actual_roles < min_por_tabla:
            for i in range(actual_roles + 1, min_por_tabla + 1):
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO roles (nombre_rol, descripcion)
                    VALUES (?, ?)
                    """,
                    (f"Rol_Auxiliar_{i}", f"Rol de respaldo generado #{i} para pruebas de volumen.")
                )
        conexion.commit()

        cursor.execute("SELECT id_rol FROM roles ORDER BY id_rol ASC")
        ids_roles = [fila[0] for fila in cursor.fetchall()]

        # 2. USUARIOS
        actual_usuarios = _contar_filas(cursor, "usuarios")
        if actual_usuarios < min_por_tabla:
            for i in range(actual_usuarios + 1, min_por_tabla + 1):
                rol_id = ids_roles[(i - 1) % len(ids_roles)]
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO usuarios (
                        nombre_usuario, nombre_completo, pin, id_rol, activo
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"usuario_{i:04d}",
                        f"Operador {i:04d}",
                        "1234",
                        rol_id,
                        1 if i % 15 != 0 else 0
                    )
                )
        conexion.commit()

        cursor.execute("SELECT id_usuario FROM usuarios WHERE activo = 1 ORDER BY id_usuario ASC")
        ids_usuarios_activos = [fila[0] for fila in cursor.fetchall()]
        if not ids_usuarios_activos:
            cursor.execute("SELECT id_usuario FROM usuarios ORDER BY id_usuario ASC")
            ids_usuarios_activos = [fila[0] for fila in cursor.fetchall()]

        # 3. PRODUCTOS (520 productos variados; mayoría en 'pieza', solo granel en 'peso')
        actual_productos = _contar_filas(cursor, "productos")
        objetivo_productos = max(min_por_tabla, TOTAL_PRODUCTOS)
        if actual_productos < objetivo_productos:
            catalogo = generar_catalogo_productos(objetivo_productos)
            for prod in catalogo[actual_productos:]:
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO productos (
                        codigo_barras, nombre, precio, tipo_venta, existencia, activo
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    prod
                )
        conexion.commit()

        cursor.execute("""
            SELECT id_producto, nombre, precio, tipo_venta, existencia
            FROM productos
            WHERE activo = 1 AND existencia > 0
            ORDER BY id_producto ASC
        """)
        productos_disponibles = cursor.fetchall()

        # 4. VENTAS Y 5. DETALLE_VENTAS
        actual_ventas = _contar_filas(cursor, "ventas")
        actual_detalles = _contar_filas(cursor, "detalle_ventas")

        consecutivos_por_fecha = {}
        cursor.execute("SELECT fecha, MAX(numero_venta) FROM ventas GROUP BY fecha")
        for fecha_str, max_num in cursor.fetchall():
            consecutivos_por_fecha[fecha_str] = int(max_num or 0)

        fecha_base = datetime.now() - timedelta(days=30)
        idx_venta = 0

        while actual_ventas < min_por_tabla or actual_detalles < min_por_tabla:
            idx_venta += 1
            dt = fecha_base + timedelta(
                days=(idx_venta % 30),
                minutes=(idx_venta * 7) % 720
            )
            fecha_str = dt.strftime("%d/%m/%Y")
            hora_str = dt.strftime("%H:%M:%S")

            consecutivos_por_fecha[fecha_str] = consecutivos_por_fecha.get(fecha_str, 0) + 1
            numero_venta = consecutivos_por_fecha[fecha_str]

            num_items = 1 if actual_detalles >= min_por_tabla else random.randint(1, 3)
            seleccion = random.sample(
                productos_disponibles,
                k=min(num_items, len(productos_disponibles))
            )

            items_validos = []
            total_venta = Decimal("0.00")

            for id_prod, _nom, precio_prod, tipo_v, exist_prod in seleccion:
                max_cant = min(float(exist_prod), 5.0)
                if tipo_v == "peso":
                    if max_cant < 0.25:
                        continue
                    cantidad = _redondear_2(random.uniform(0.25, max_cant))
                else:
                    max_piezas = int(min(float(exist_prod), 5))
                    if max_piezas < 1:
                        continue
                    cantidad = float(random.randint(1, max_piezas))

                if cantidad <= 0:
                    continue

                precio_u = Decimal(str(precio_prod)).quantize(Decimal("0.01"))
                cant_d = Decimal(str(cantidad))
                subtotal_d = (cant_d * precio_u).quantize(Decimal("0.01"))
                total_venta += subtotal_d
                items_validos.append((id_prod, float(cant_d), float(precio_u), float(subtotal_d)))

            if not items_validos:
                cursor.execute("UPDATE productos SET existencia = 50.0 WHERE existencia < 10.0")
                cursor.execute("""
                    SELECT id_producto, nombre, precio, tipo_venta, existencia
                    FROM productos WHERE activo = 1 AND existencia > 0
                """)
                productos_disponibles = cursor.fetchall()
                continue

            total_f = float(total_venta)
            pago_f = _redondear_2(total_f + random.choice([0.0, 5.0, 10.0, 20.0, 50.0]))
            cambio_f = _redondear_2(max(0.0, pago_f - total_f))
            id_usr = ids_usuarios_activos[(idx_venta - 1) % len(ids_usuarios_activos)]

            cursor.execute(
                """
                INSERT INTO ventas (
                    numero_venta, fecha, hora, total, pago, cambio, id_usuario
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (numero_venta, fecha_str, hora_str, total_f, pago_f, cambio_f, id_usr)
            )
            id_venta = cursor.lastrowid
            actual_ventas += 1

            for id_prod, cant_f, prec_f, sub_f in items_validos:
                cursor.execute(
                    """
                    INSERT INTO detalle_ventas (
                        id_venta, id_producto, cantidad, precio_unitario, subtotal
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (id_venta, id_prod, cant_f, prec_f, sub_f)
                )
                actual_detalles += 1

                cursor.execute(
                    """
                    UPDATE productos
                    SET existencia = MAX(0.0, ROUND(existencia - ?, 2))
                    WHERE id_producto = ?
                    """,
                    (cant_f, id_prod)
                )

            if idx_venta % 100 == 0:
                conexion.commit()

        conexion.commit()

        # 6. AUDITORIA_PRODUCTOS
        actual_auditoria = _contar_filas(cursor, "auditoria_productos")
        if actual_auditoria < min_por_tabla and productos_disponibles:
            faltan = min_por_tabla - actual_auditoria
            for j in range(faltan):
                id_prod, _nom, precio_prod, _tv, _ex = productos_disponibles[j % len(productos_disponibles)]
                cursor.execute(
                    """
                    INSERT INTO auditoria_productos (
                        id_producto, accion, campo_modificado,
                        valor_anterior, valor_nuevo, fecha_hora
                    )
                    VALUES (?, 'SEED_CHECK', 'precio', ?, ?, datetime('now', 'localtime'))
                    """,
                    (id_prod, str(precio_prod), str(precio_prod))
                )
            conexion.commit()

        tablas = [
            "roles",
            "usuarios",
            "productos",
            "ventas",
            "detalle_ventas",
            "auditoria_productos",
        ]
        print("=== CONTEO DE REGISTROS POR TABLA ===")
        for t in tablas:
            print(f"  - {t}: {_contar_filas(cursor, t)} registros")

        with open("dml_respaldo.sql", "w", encoding="utf-8") as f:
            f.write("-- Respaldo DML generado automáticamente para Proyecto_TBD\n")
            f.write("PRAGMA foreign_keys = OFF;\nBEGIN TRANSACTION;\n")
            for linea in conexion.iterdump():
                if linea.startswith("INSERT INTO"):
                    f.write(linea + "\n")
            f.write("COMMIT;\nPRAGMA foreign_keys = ON;\n")

        print("\nArchivo 'dml_respaldo.sql' generado correctamente.")

    finally:
        conexion.close()


if __name__ == "__main__":
    poblar_base_datos(MIN_REGISTROS)