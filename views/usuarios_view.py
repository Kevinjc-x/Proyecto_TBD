import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from database.usuario_dao import (
    listar_roles,
    listar_usuarios,
    crear_usuario,
    cambiar_estado_usuario,
)
from utils.estilos import COLORES, FUENTES, estilo_boton


class UsuariosView:

    def __init__(self, parent, volver_menu=None):
        self.frame = tk.Frame(parent, bg=COLORES["fondo"])
        self.volver_menu = volver_menu
        self.roles = []
        self.crear_interfaz()
        self.cargar_roles()
        self.cargar_usuarios()

    def crear_interfaz(self):
        titulo = tk.Label(
            self.frame,
            text="👥 ADMINISTRACIÓN DE USUARIOS Y ROLES",
            font=FUENTES["titulo"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=(18, 8))

        frame_top = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_top.pack(pady=8)

        btn_nuevo = tk.Button(
            frame_top,
            text="➕ NUEVO USUARIO",
            width=18,
            font=FUENTES["boton"],
            command=self.abrir_nuevo_usuario
        )
        estilo_boton(btn_nuevo, "primario")
        btn_nuevo.pack(side="left", padx=6)

        btn_estado = tk.Button(
            frame_top,
            text="🔄 ACTIVAR / DESACTIVAR",
            width=22,
            font=FUENTES["boton"],
            command=self.alternar_estado
        )
        estilo_boton(btn_estado, "secundario")
        btn_estado.pack(side="left", padx=6)

        btn_actualizar = tk.Button(
            frame_top,
            text="🔄 ACTUALIZAR",
            width=15,
            font=FUENTES["boton"],
            command=self.cargar_usuarios
        )
        estilo_boton(btn_actualizar, "secundario")
        btn_actualizar.pack(side="left", padx=6)

        btn_menu = tk.Button(
            frame_top,
            text="↩️ MENÚ",
            width=14,
            font=FUENTES["boton"],
            command=self.ir_al_menu
        )
        estilo_boton(btn_menu, "secundario")
        btn_menu.pack(side="left", padx=6)

        frame_tabla = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_tabla.pack(fill="both", expand=True, padx=30, pady=12)

        columnas = ("id", "usuario", "nombre", "rol", "estado")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings")

        self.tabla.heading("id", text="ID")
        self.tabla.heading("usuario", text="Usuario")
        self.tabla.heading("nombre", text="Nombre completo")
        self.tabla.heading("rol", text="Rol")
        self.tabla.heading("estado", text="Estado")

        self.tabla.column("id", width=60, anchor="center")
        self.tabla.column("usuario", width=150, anchor="center")
        self.tabla.column("nombre", width=240)
        self.tabla.column("rol", width=150, anchor="center")
        self.tabla.column("estado", width=110, anchor="center")

        self.tabla.pack(fill="both", expand=True)

    def cargar_roles(self):
        self.roles = listar_roles()

    def cargar_usuarios(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        usuarios = listar_usuarios()
        for u in usuarios:
            estado_texto = "ACTIVO" if u["activo"] == 1 else "INACTIVO"
            self.tabla.insert(
                "",
                tk.END,
                iid=str(u["id_usuario"]),
                values=(
                    u["id_usuario"],
                    u["nombre_usuario"],
                    u["nombre_completo"],
                    u["nombre_rol"],
                    estado_texto,
                )
            )

    def abrir_nuevo_usuario(self):
        if not self.roles:
            self.cargar_roles()

        ventana = tk.Toplevel(self.frame)
        ventana.title("➕ Nuevo usuario")
        ventana.geometry("400x350")
        ventana.configure(bg=COLORES["tarjeta"])
        ventana.resizable(False, False)

        tk.Label(ventana, text="Usuario (login):", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(15, 2))
        txt_usuario = tk.Entry(ventana, width=30, font=FUENTES["entrada"], bg=COLORES["azul_hielo"], fg=COLORES["texto"], relief="solid", bd=1)
        txt_usuario.pack()

        tk.Label(ventana, text="Nombre completo:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(10, 2))
        txt_nombre = tk.Entry(ventana, width=30, font=FUENTES["entrada"], bg=COLORES["azul_hielo"], fg=COLORES["texto"], relief="solid", bd=1)
        txt_nombre.pack()

        tk.Label(ventana, text="PIN de acceso:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(10, 2))
        txt_pin = tk.Entry(ventana, width=30, font=FUENTES["entrada"], bg=COLORES["azul_hielo"], fg=COLORES["texto"], relief="solid", bd=1, show="*")
        txt_pin.pack()

        tk.Label(ventana, text="Rol:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(10, 2))
        nombres_roles = [r["nombre_rol"] for r in self.roles]
        combo_rol = ttk.Combobox(
            ventana,
            values=nombres_roles,
            state="readonly",
            width=28,
            font=FUENTES["entrada"]
        )
        if nombres_roles:
            combo_rol.current(0)
        combo_rol.pack()

        def guardar():
            try:
                rol_sel = combo_rol.get()
                rol_obj = next((r for r in self.roles if r["nombre_rol"] == rol_sel), None)
                if not rol_obj:
                    raise ValueError("Selecciona un rol válido.")

                crear_usuario(
                    txt_usuario.get(),
                    txt_nombre.get(),
                    txt_pin.get(),
                    rol_obj["id_rol"]
                )
                ventana.destroy()
                self.cargar_usuarios()
                messagebox.showinfo("Éxito", "Usuario creado correctamente.")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Ese nombre de usuario ya existe.")
            except ValueError as e:
                messagebox.showwarning("Datos inválidos", str(e))

        btn_g = tk.Button(ventana, text="💾 GUARDAR", width=15, height=2, font=FUENTES["boton"], command=guardar)
        estilo_boton(btn_g, "primario")
        btn_g.pack(pady=18)

    def alternar_estado(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona un usuario.")
            return

        id_usuario = int(seleccion[0])
        valores = self.tabla.item(str(id_usuario), "values")
        estado_actual = valores[4]
        nuevo_activo = 0 if estado_actual == "ACTIVO" else 1

        cambiar_estado_usuario(id_usuario, nuevo_activo)
        self.cargar_usuarios()
        messagebox.showinfo("Éxito", "Estado del usuario actualizado.")

    def ir_al_menu(self):
        if callable(self.volver_menu):
            self.volver_menu()