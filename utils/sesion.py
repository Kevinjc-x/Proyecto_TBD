class SesionActual:
    usuario = None

    @classmethod
    def iniciar(cls, datos_usuario):
        cls.usuario = datos_usuario

    @classmethod
    def cerrar(cls):
        cls.usuario = None

    @classmethod
    def esta_autenticado(cls):
        return cls.usuario is not None

    @classmethod
    def nombre_completo(cls):
        if not cls.usuario:
            return "Invitado"
        return cls.usuario.get("nombre_completo", "Usuario")

    @classmethod
    def nombre_rol(cls):
        if not cls.usuario:
            return "Sin rol"
        return cls.usuario.get("nombre_rol", "Sin rol")

    @classmethod
    def id_usuario(cls):
        if not cls.usuario:
            return None
        return cls.usuario.get("id_usuario")

    @classmethod
    def tiene_permiso(cls, clave_permiso):
        if not cls.usuario:
            return False
        permisos = cls.usuario.get("permisos", {})
        return bool(permisos.get(clave_permiso, False))