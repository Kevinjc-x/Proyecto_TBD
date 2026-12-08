import tkinter as tk
from tkinter import messagebox

from database.usuario_dao import autenticar_usuario
from utils.sesion import SesionActual


class LoginView:

    def __init__(self, parent, al_iniciar_sesion):
        self.parent = parent
        self.al_iniciar_sesion = al_iniciar_sesion
        self.frame = tk.Frame(parent)
        self.crear_interfaz()

    def crear_interfaz(self):
        contenedor = tk.Frame(self.frame)
        contenedor.place(relx=0.5, rely=0.5, anchor="center")

        titulo = tk.Label(
            contenedor,
            text="TIENDA DE ABARROTES",
            font=("Arial", 22, "bold")
        )
        titulo.pack(pady=(0, 5))

        subtitulo = tk.Label(
            contenedor,
            text="Inicio de sesión — Control de acceso por rol",
            font=("Arial", 11)
        )
        subtitulo.pack(pady=(0, 20))

        tk.Label(contenedor, text="Usuario:", font=("Arial", 11)).pack(anchor="w")
        self.txt_usuario = tk.Entry(contenedor, width=30, font=("Arial", 12))
        self.txt_usuario.pack(pady=(3, 12))
        self.txt_usuario.bind("<Return>", lambda event: self.txt_pin.focus())

        tk.Label(contenedor, text="PIN de acceso:", font=("Arial", 11)).pack(anchor="w")
        self.txt_pin = tk.Entry(contenedor, width=30, font=("Arial", 12), show="*")
        self.txt_pin.pack(pady=(3, 18))
        self.txt_pin.bind("<Return>", lambda event: self.ingresar())

        btn_ingresar = tk.Button(
            contenedor,
            text="INICIAR SESIÓN",
            width=24,
            height=2,
            font=("Arial", 11, "bold"),
            command=self.ingresar
        )
        btn_ingresar.pack(pady=(0, 12))

        ayuda = tk.Label(
            contenedor,
            text=(
                "Usuarios iniciales (PIN: 1234):\n"
                "Admin: daniel, veneranda | Cajero: luis, maria\n"
                "Almacenista: victor | Consultor: marco"
            ),
            font=("Arial", 9),
            justify="center"
        )
        ayuda.pack(pady=(5, 0))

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