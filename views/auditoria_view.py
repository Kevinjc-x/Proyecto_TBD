import tkinter as tk
from tkinter import ttk, messagebox

from database.database import conectar


class AuditoriaView:

    def __init__(self, parent, volver_menu=None):
        self.frame = tk.Frame(parent)
        self.volver_menu = volver_menu
        self.crear_interfaz()
        self.cargar_auditoria()

    def crear_interfaz(self):
        titulo = tk.Label(
            self.frame,
            text="AUDITORÍA DE PRODUCTOS (TRIGGERS)",
            font=("Arial", 20, "bold")
        )
        titulo.pack(pady=(20, 10))

        frame_top = tk.Frame(self.frame)
        frame_top.pack(pady=8)

        btn_actualizar = tk.Button(
            frame_top,
            text="ACTUALIZAR",
            width=15,
            command=self.cargar_auditoria
        )
        btn_actualizar.pack(side="left", padx=6)

        btn_menu = tk.Button(
            frame_top,
            text="VOLVER AL MENÚ",
            width=18,
            command=self.ir_al_menu
        )
        btn_menu.pack(side="left", padx=6)

        frame_tabla = tk.Frame(self.frame)
        frame_tabla.pack(fill="both", expand=True, padx=25, pady=15)

        columnas = ("id", "producto", "accion", "campo", "anterior", "nuevo", "fecha")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings")

        self.tabla.heading("id", text="ID")
        self.tabla.heading("producto", text="Producto")
        self.tabla.heading("accion", text="Acción")
        self.tabla.heading("campo", text="Campo")
        self.tabla.heading("anterior", text="Valor anterior")
        self.tabla.heading("nuevo", text="Valor nuevo")
        self.tabla.heading("fecha", text="Fecha / Hora")

        self.tabla.column("id", width=55, anchor="center")
        self.tabla.column("producto", width=180)
        self.tabla.column("accion", width=90, anchor="center")
        self.tabla.column("campo", width=120, anchor="center")
        self.tabla.column("anterior", width=110, anchor="center")
        self.tabla.column("nuevo", width=110, anchor="center")
        self.tabla.column("fecha", width=150, anchor="center")

        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def cargar_auditoria(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        conexion = conectar()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                SELECT
                    a.id_auditoria,
                    COALESCE(p.nombre, 'ID ' || a.id_producto),
                    a.accion,
                    a.campo_modificado,
                    COALESCE(a.valor_anterior, '-'),
                    COALESCE(a.valor_nuevo, '-'),
                    a.fecha_hora
                FROM auditoria_productos a
                LEFT JOIN productos p ON a.id_producto = p.id_producto
                ORDER BY a.id_auditoria DESC
                LIMIT 300
            """)
            filas = cursor.fetchall()

            for fila in filas:
                self.tabla.insert("", tk.END, values=fila)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la auditoría:\n{e}")
        finally:
            conexion.close()

    def ir_al_menu(self):
        if callable(self.volver_menu):
            self.volver_menu()