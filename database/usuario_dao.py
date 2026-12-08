from database.database import conectar


PERMISOS_POR_ROL = {
    "Administrador": {
        "ventas": True,
        "productos_ver": True,
        "productos_editar": True,
        "historial": True,
        "auditoria": True,
        "usuarios": True,
    },
    "Cajero": {
        "ventas": True,
        "productos_ver": True,
        "productos_editar": False,
        "historial": True,
        "auditoria": False,
        "usuarios": False,
    },
    "Almacenista": {
        "ventas": False,
        "productos_ver": True,
        "productos_editar": True,
        "historial": False,
        "auditoria": True,
        "usuarios": False,
    },
    "Consultor": {
        "ventas": False,
        "productos_ver": True,
        "productos_editar": False,
        "historial": True,
        "auditoria": False,
        "usuarios": False,
    },
}


def autenticar_usuario(nombre_usuario, pin):
    nombre_limpio = (nombre_usuario or "").strip().lower()
    pin_limpio = (pin or "").strip()

    if not nombre_limpio or not pin_limpio:
        return None

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            u.id_usuario,
            u.nombre_usuario,
            u.nombre_completo,
            u.id_rol,
            r.nombre_rol,
            r.descripcion,
            u.activo
        FROM usuarios u
        INNER JOIN roles r ON u.id_rol = r.id_rol
        WHERE LOWER(u.nombre_usuario) = ?
          AND u.pin = ?
          AND u.activo = 1
    """, (nombre_limpio, pin_limpio))

    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    nombre_rol = fila[4]
    permisos = PERMISOS_POR_ROL.get(nombre_rol, {
        "ventas": False,
        "productos_ver": False,
        "productos_editar": False,
        "historial": False,
        "auditoria": False,
        "usuarios": False,
    }).copy()

    return {
        "id_usuario": fila[0],
        "nombre_usuario": fila[1],
        "nombre_completo": fila[2],
        "id_rol": fila[3],
        "nombre_rol": nombre_rol,
        "descripcion_rol": fila[5],
        "activo": fila[6],
        "permisos": permisos,
    }


def listar_roles():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id_rol, nombre_rol, descripcion
        FROM roles
        ORDER BY id_rol ASC
    """)

    filas = cursor.fetchall()
    conexion.close()

    return [
        {
            "id_rol": fila[0],
            "nombre_rol": fila[1],
            "descripcion": fila[2],
        }
        for fila in filas
    ]


def listar_usuarios():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            u.id_usuario,
            u.nombre_usuario,
            u.nombre_completo,
            u.id_rol,
            r.nombre_rol,
            u.activo
        FROM usuarios u
        INNER JOIN roles r ON u.id_rol = r.id_rol
        ORDER BY u.id_usuario ASC
    """)

    filas = cursor.fetchall()
    conexion.close()

    return [
        {
            "id_usuario": fila[0],
            "nombre_usuario": fila[1],
            "nombre_completo": fila[2],
            "id_rol": fila[3],
            "nombre_rol": fila[4],
            "activo": fila[5],
        }
        for fila in filas
    ]


def crear_usuario(nombre_usuario, nombre_completo, pin, id_rol):
    usuario_limpio = (nombre_usuario or "").strip().lower()
    nombre_limpio = (nombre_completo or "").strip()
    pin_limpio = (pin or "").strip()

    if not usuario_limpio or not nombre_limpio or not pin_limpio:
        raise ValueError("Usuario, nombre completo y PIN son obligatorios.")

    conexion = conectar()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            INSERT INTO usuarios (nombre_usuario, nombre_completo, pin, id_rol, activo)
            VALUES (?, ?, ?, ?, 1)
        """, (usuario_limpio, nombre_limpio, pin_limpio, int(id_rol)))
        conexion.commit()
        return cursor.lastrowid
    finally:
        conexion.close()


def cambiar_estado_usuario(id_usuario, activo):
    conexion = conectar()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            UPDATE usuarios
            SET activo = ?
            WHERE id_usuario = ?
        """, (1 if activo else 0, int(id_usuario)))
        conexion.commit()
        return cursor.rowcount
    finally:
        conexion.close()