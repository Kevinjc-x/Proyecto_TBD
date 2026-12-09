import tkinter as tk
from tkinter import messagebox

from database.usuario_dao import autenticar_usuario
from utils.estilos import COLORES, FUENTES, estilo_boton
from utils.sesion import SesionActual


class LoginView:

    def __init__(self, parent, al_iniciar_sesion):
        self.parent = parent
        self.al_iniciar_sesion = al_iniciar_sesion
        self.frame = tk.Frame(parent, bg=COLORES["fondo"])
        self.crear_interfaz()

    def crear_interfaz(self):
        tarjeta = tk.Frame(
            self.frame,
            bg=COLORES["tarjeta"],
            padx=36,
            pady=32,
            highlightbackground=COLORES["azul_borde"],
            highlightthickness=2
        )
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        titulo = tk.Label(
            tarjeta,
            text="💠 TIENDA DE ABARROTES",
            font=FUENTES["titulo"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=(0, 4))

        subtitulo = tk.Label(
            tarjeta,
            text="🔐 Acceso al sistema · Control de roles",
            font=FUENTES["subtitulo"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto_suave"]
        )
        subtitulo.pack(pady=(0, 20))

        tk.Label(
            tarjeta,
            text="👤 Usuario:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        ).pack(anchor="w")
        self.txt_usuario = tk.Entry(
            tarjeta,
            width=30,
            font=FUENTES["entrada"],
            bg=COLORES["azul_hielo"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1
        )
        self.txt_usuario.pack(pady=(4, 12), ipady=4)
        self.txt_usuario.bind("<Return>", lambda event: self.txt_pin.focus())

        tk.Label(
            tarjeta,
            text="🔑 PIN de acceso:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        ).pack(anchor="w")
        self.txt_pin = tk.Entry(
            tarjeta,
            width=30,
            font=FUENTES["entrada"],
            bg=COLORES["azul_hielo"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1,
            show="*"
        )
        self.txt_pin.pack(pady=(4, 18), ipady=4)
        self.txt_pin.bind("<Return>", lambda event: self.ingresar())

        btn_ingresar = tk.Button(
            tarjeta,
            text="🚀 INICIAR SESIÓN",
            width=24,
            height=2,
            font=FUENTES["boton"],
            command=self.ingresar
        )
        estilo_boton(btn_ingresar, "primario")
        btn_ingresar.pack(pady=(0, 14))

        ayuda = tk.Label(
            tarjeta,
            text=(
                "💡 Usuarios iniciales (PIN: 1234)\n"
                "Admin: daniel, veneranda  |  Cajero: luis, maria\n"
                "Almacenista: victor  |  Consultor: marco"
            ),
            font=FUENTES["ayuda"],
            bg=COLORES["azul_hielo"],
            fg=COLORES["texto"],
            padx=12,
            pady=8,
            justify="center"
        )
        ayuda.pack(fill="x")

        self.txt_usuario.focus()

    def ingresar(self):
        usuario = self.txt_usuario.get().strip()
        pin = self.txt_pin.get().strip()

        if not usuario or not pin:
            messagebox.showwarning("Atención", "Ingresa tu usuario y tu PIN.")
            return

        datos_usuario = autenticar_usuario(usuario, pin)

        if datos_usuario is None:
            messagebox.showerror(
                "Acceso denegado",
                "Usuario o PIN incorrectos, o usuario inactivo."
            )
            self.txt_pin.delete(0, tk.END)
            self.txt_pin.focus()
            return

        SesionActual.iniciar(datos_usuario)

        if callable(self.al_iniciar_sesion):
            self.al_iniciar_sesion()