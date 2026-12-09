import tkinter as tk
from tkinter import messagebox

from utils.estilos import COLORES, FUENTES, aplicar_estilo_ttk, estilo_boton
from utils.sesion import SesionActual
from views.login_view import LoginView
from views.venta_view import VentaView
from views.historial_view import HistorialView


class VentanaPrincipal:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Tienda de Abarrotes · Sistema TBD")
        self.ventana.geometry("880x650")
        self.ventana.minsize(740, 540)
        self.ventana.configure(bg=COLORES["fondo"])
        aplicar_estilo_ttk(self.ventana)

        self.mostrar_login()

    def limpiar_ventana(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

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

    def mostrar_menu(self):
        self.limpiar_ventana()
        self.crear_interfaz()

    def crear_interfaz(self):
        self.frame_principal = tk.Frame(self.ventana, bg=COLORES["fondo"])
        self.frame_principal.pack(fill="both", expand=True)

        barra_sesion = tk.Frame(
            self.frame_principal,
            bg=COLORES["tarjeta"],
            padx=18,
            pady=10,
            highlightbackground=COLORES["borde"],
            highlightthickness=1
        )
        barra_sesion.pack(fill="x", padx=20, pady=(14, 0))

        info_usuario = tk.Label(
            barra_sesion,
            text=(
                f"👤 Usuario: {SesionActual.nombre_completo()}   ·   "
                f"🛡️ Rol: {SesionActual.nombre_rol()}"
            ),
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        info_usuario.pack(side="left")

        btn_cambiar_usuario = tk.Button(
            barra_sesion,
            text="🚪 Cerrar sesión",
            font=FUENTES["boton"],
            padx=12,
            pady=4,
            command=self.cerrar_sesion
        )
        estilo_boton(btn_cambiar_usuario, "secundario")
        btn_cambiar_usuario.pack(side="right")

        tarjeta_menu = tk.Frame(
            self.frame_principal,
            bg=COLORES["tarjeta"],
            padx=40,
            pady=24,
            highlightbackground=COLORES["azul_borde"],
            highlightthickness=1
        )
        tarjeta_menu.pack(pady=(24, 20))

        titulo = tk.Label(
            tarjeta_menu,
            text="💠 TIENDA DE ABARROTES",
            font=FUENTES["titulo"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=(0, 4))

        subtitulo = tk.Label(
            tarjeta_menu,
            text="Panel principal · Selecciona un módulo",
            font=FUENTES["subtitulo"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto_suave"]
        )
        subtitulo.pack(pady=(0, 18))

        puede_ventas = SesionActual.tiene_permiso("ventas")
        puede_productos = SesionActual.tiene_permiso("productos_ver")
        puede_historial = SesionActual.tiene_permiso("historial")
        puede_usuarios = SesionActual.tiene_permiso("usuarios")
        puede_auditoria = SesionActual.tiene_permiso("auditoria")

        opciones = [
            ("🛒 VENTAS", puede_ventas, self.abrir_ventas, "primario"),
            ("📦 PRODUCTOS", puede_productos, self.abrir_productos, "primario"),
            ("🧾 HISTORIAL", puede_historial, self.abrir_historial, "primario"),
            ("⚡ AUDITORÍA (TRIGGERS)", puede_auditoria, self.abrir_auditoria, "secundario"),
            ("👥 USUARIOS Y ROLES", puede_usuarios, self.abrir_usuarios, "secundario"),
            ("🚪 SALIR", True, self.ventana.destroy, "peligro"),
        ]

        for texto_btn, habilitado, comando, variante in opciones:
            btn = tk.Button(
                tarjeta_menu,
                text=texto_btn,
                width=28,
                height=2,
                font=FUENTES["boton_menu"],
                state=("normal" if habilitado else "disabled"),
                command=comando
            )
            estilo_boton(btn, variante if habilitado else "secundario")
            btn.pack(pady=6)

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