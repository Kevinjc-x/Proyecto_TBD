import tkinter as tk
from tkinter import messagebox

from utils.sesion import SesionActual
from views.login_view import LoginView
from views.venta_view import VentaView
from views.historial_view import HistorialView


class VentanaPrincipal:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Tienda de Abarrotes")
        self.ventana.geometry("850x620")
        self.ventana.minsize(720, 520)

        self.mostrar_login()

    # -----------------------------------------
    # LIMPIAR VENTANA
    # -----------------------------------------

    def limpiar_ventana(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    # -----------------------------------------
    # LOGIN Y SESIÓN
    # -----------------------------------------

    def mostrar_login(self):
        SesionActual.cerrar()
        self.limpiar_ventana()
        vista_login = LoginView(
            self.ventana,
            al_iniciar_sesion=self.mostrar_menu
        )
        vista_login.frame.pack(fill="both", expand=True)

    def cerrar_sesion(self):
        if messagebox.askyesno("Cerrar sesión", "¿Deseas cerrar la sesión actual?"):
            self.mostrar_login()

    # -----------------------------------------
    # MENÚ PRINCIPAL
    # -----------------------------------------

    def mostrar_menu(self):
        self.limpiar_ventana()
        self.crear_interfaz()

    def crear_interfaz(self):
        self.frame_principal = tk.Frame(self.ventana)
        self.frame_principal.pack(fill="both", expand=True)

        barra_sesion = tk.Frame(self.frame_principal)
        barra_sesion.pack(fill="x", padx=20, pady=(12, 0))

        info_usuario = tk.Label(
            barra_sesion,
            text=(
                f"Usuario: {SesionActual.nombre_completo()}  |  "
                f"Rol: {SesionActual.nombre_rol()}"
            ),
            font=("Arial", 10, "bold")
        )
        info_usuario.pack(side="left")

        btn_cambiar_usuario = tk.Button(
            barra_sesion,
            text="CAMBIAR USUARIO",
            font=("Arial", 9),
            command=self.cerrar_sesion
        )
        btn_cambiar_usuario.pack(side="right")

        titulo = tk.Label(
            self.frame_principal,
            text="TIENDA DE ABARROTES",
            font=("Arial", 24, "bold")
        )
        titulo.pack(pady=(35, 25))

        puede_ventas = SesionActual.tiene_permiso("ventas")
        puede_productos = SesionActual.tiene_permiso("productos_ver")
        puede_historial = SesionActual.tiene_permiso("historial")
        puede_usuarios = SesionActual.tiene_permiso("usuarios")
        puede_auditoria = SesionActual.tiene_permiso("auditoria")

        boton_ventas = tk.Button(
            self.frame_principal,
            text="VENTAS",
            width=26,
            height=2,
            font=("Arial", 13),
            state=("normal" if puede_ventas else "disabled"),
            command=self.abrir_ventas
        )
        boton_ventas.pack(pady=8)

        boton_productos = tk.Button(
            self.frame_principal,
            text="PRODUCTOS",
            width=26,
            height=2,
            font=("Arial", 13),
            state=("normal" if puede_productos else "disabled"),
            command=self.abrir_productos
        )
        boton_productos.pack(pady=8)

        boton_historial = tk.Button(
            self.frame_principal,
            text="HISTORIAL",
            width=26,
            height=2,
            font=("Arial", 13),
            state=("normal" if puede_historial else "disabled"),
            command=self.abrir_historial
        )
        boton_historial.pack(pady=8)

        boton_auditoria = tk.Button(
            self.frame_principal,
            text="AUDITORÍA (TRIGGERS)",
            width=26,
            height=2,
            font=("Arial", 13),
            state=("normal" if puede_auditoria else "disabled"),
            command=self.abrir_auditoria
        )
        boton_auditoria.pack(pady=8)

        boton_usuarios = tk.Button(
            self.frame_principal,
            text="USUARIOS Y ROLES",
            width=26,
            height=2,
            font=("Arial", 13),
            state=("normal" if puede_usuarios else "disabled"),
            command=self.abrir_usuarios
        )
        boton_usuarios.pack(pady=8)

        boton_salir = tk.Button(
            self.frame_principal,
            text="SALIR",
            width=26,
            height=2,
            font=("Arial", 13),
            command=self.ventana.destroy
        )
        boton_salir.pack(pady=8)

    # -----------------------------------------
    # NAVEGACIÓN A MÓDULOS
    # -----------------------------------------

    def abrir_ventas(self):
        if not SesionActual.tiene_permiso("ventas"):
            messagebox.showwarning("Acceso restringido", "Tu rol no tiene permiso para realizar ventas.")
            return
        self.limpiar_ventana()
        from controllers.venta_controller import VentaController

        controller = VentaController()
        vista = VentaView(
            self.ventana,
            controller,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)

    def abrir_productos(self):
        if not SesionActual.tiene_permiso("productos_ver"):
            messagebox.showwarning("Acceso restringido", "Tu rol no tiene permiso para ver productos.")
            return
        self.limpiar_ventana()
        from views.productos_view import ProductosView

        vista = ProductosView(
            self.ventana,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)

    def abrir_historial(self):
        if not SesionActual.tiene_permiso("historial"):
            messagebox.showwarning("Acceso restringido", "Tu rol no tiene permiso para ver el historial.")
            return
        self.limpiar_ventana()
        vista = HistorialView(
            self.ventana,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)

    def abrir_auditoria(self):
        if not SesionActual.tiene_permiso("auditoria"):
            messagebox.showwarning("Acceso restringido", "Tu rol no tiene permiso para ver la auditoría.")
            return
        self.limpiar_ventana()
        from views.auditoria_view import AuditoriaView

        vista = AuditoriaView(
            self.ventana,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)

    def abrir_usuarios(self):
        if not SesionActual.tiene_permiso("usuarios"):
            messagebox.showwarning("Acceso restringido", "Solo los administradores pueden gestionar usuarios.")
            return
        self.limpiar_ventana()
        from views.usuarios_view import UsuariosView

        vista = UsuariosView(
            self.ventana,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)


if __name__ == "__main__":
    from database.database import crear_tablas
    crear_tablas()
    ventana = tk.Tk()
    VentanaPrincipal(ventana)
    ventana.mainloop()