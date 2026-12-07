import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from database.venta_dao import (
    obtener_ventas_por_fecha,
    obtener_detalles_venta,
    obtener_resumen_dia
)


class HistorialView:

    def __init__(self, parent, volver_menu=None):
        self.frame = tk.Frame(parent)
        self.volver_menu = volver_menu

        self.crear_interfaz()
        self.cargar_dia_actual()

    # -----------------------------------------
    # INTERFAZ
    # -----------------------------------------

    def crear_interfaz(self):
        titulo = tk.Label(
            self.frame,
            text="HISTORIAL DE VENTAS",
            font=("Arial", 22, "bold")
        )
        titulo.pack(pady=(20, 15))

        # -----------------------------------------
        # Contenedor de Fecha y Botones
        # -----------------------------------------
        frame_fecha = tk.Frame(self.frame)
        frame_fecha.pack(pady=10)

        lbl_fecha = tk.Label(
            frame_fecha,
            text="Fecha:",
            font=("Arial", 12)
        )
        lbl_fecha.pack(side="left", padx=5)

        self.txt_fecha = tk.Entry(
            frame_fecha,
            width=15,
            font=("Arial", 12)
        )
        self.txt_fecha.pack(side="left", padx=5)

        self.btn_actualizar = tk.Button(
            frame_fecha,
            text="ACTUALIZAR",
            width=12,
            command=self.cargar_historial
        )
        self.btn_actualizar.pack(side="left", padx=5)

        self.btn_menu = tk.Button(
            frame_fecha,
            text="VOLVER AL MENÚ",
            width=15,
            command=self.ir_al_menu
        )
        self.btn_menu.pack(side="left", padx=5)

        # -----------------------------------------
        # Tabla de ventas
        # -----------------------------------------
        frame_tabla = tk.Frame(self.frame)
        frame_tabla.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        columnas = ("numero", "hora", "total")

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings"
        )

        self.tabla.heading("numero", text="Venta")
        self.tabla.heading("hora", text="Hora")
        self.tabla.heading("total", text="Total")

        self.tabla.column("numero", width=100, anchor="center")
        self.tabla.column("hora", width=150, anchor="center")
        self.tabla.column("total", width=150, anchor="center")

        self.tabla.pack(fill="both", expand=True)

        self.tabla.bind(
            "<Double-1>",
            lambda event: self.mostrar_detalles()
        )

        # -----------------------------------------
        # Resumen
        # -----------------------------------------
        frame_resumen = tk.Frame(self.frame)
        frame_resumen.pack(fill="x", padx=40, pady=10)

        self.lbl_numero_ventas = tk.Label(
            frame_resumen,
            text="Número de ventas: 0",
            font=("Arial", 13, "bold")
        )
        self.lbl_numero_ventas.pack(anchor="w")

        self.lbl_total_vendido = tk.Label(
            frame_resumen,
            text="Total vendido: $0.00",
            font=("Arial", 13, "bold")
        )
        self.lbl_total_vendido.pack(anchor="w")

        # -----------------------------------------
        # Productos vendidos
        # -----------------------------------------
        lbl_productos = tk.Label(
            self.frame,
            text="PRODUCTOS VENDIDOS",
            font=("Arial", 14, "bold")
        )
        lbl_productos.pack(pady=(10, 5))

        columnas_productos = ("producto", "cantidad")

        self.tabla_productos = ttk.Treeview(
            self.frame,
            columns=columnas_productos,
            show="headings",
            height=6
        )

        self.tabla_productos.heading("producto", text="Producto")
        self.tabla_productos.heading("cantidad", text="Cantidad")

        self.tabla_productos.column("producto", width=300)
        self.tabla_productos.column("cantidad", width=120, anchor="center")

        self.tabla_productos.pack(
            fill="x",
            padx=40,
            pady=(0, 20)
        )

    # -----------------------------------------
    # CARGAR FECHA ACTUAL
    # -----------------------------------------

    def cargar_dia_actual(self):
        fecha = datetime.now().strftime("%d/%m/%Y")
        self.txt_fecha.delete(0, tk.END)
        self.txt_fecha.insert(0, fecha)
        self.cargar_historial()

    # -----------------------------------------
    # CARGAR HISTORIAL
    # -----------------------------------------

    def cargar_historial(self):
        fecha = self.txt_fecha.get().strip()

        if not fecha:
            messagebox.showwarning("Atención", "Ingresa una fecha.")
            return

        try:
            ventas = obtener_ventas_por_fecha(fecha)
            resumen = obtener_resumen_dia(fecha)

            for fila in self.tabla.get_children():
                self.tabla.delete(fila)

            for venta in ventas:
                self.tabla.insert(
                    "",
                    tk.END,
                    iid=str(venta["id_venta"]),
                    values=(
                        f"#{venta['numero_venta']}",
                        venta["hora"],
                        f"${float(venta['total']):.2f}"
                    )
                )

            self.lbl_numero_ventas.config(
                text=f"Número de ventas: {resumen['numero_ventas']}"
            )

            self.lbl_total_vendido.config(
                text=f"Total vendido: ${float(resumen['total_vendido']):.2f}"
            )

            for fila in self.tabla_productos.get_children():
                self.tabla_productos.delete(fila)

            for producto in resumen["productos"]:
                self.tabla_productos.insert(
                    "",
                    tk.END,
                    values=(
                        producto["nombre"],
                        producto["cantidad"]
                    )
                )

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"No se pudo cargar el historial.\n\n{e}"
            )

    # -----------------------------------------
    # DETALLES DE UNA VENTA
    # -----------------------------------------

    def mostrar_detalles(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            return

        id_venta = int(seleccion[0])
        detalles = obtener_detalles_venta(id_venta)

        if not detalles:
            messagebox.showinfo(
                "Detalles",
                "Esta venta no tiene productos registrados."
            )
            return

        texto = ""
        for detalle in detalles:
            texto += (
                f"{detalle['nombre']}\n"
                f"Cantidad: {detalle['cantidad']}\n"
                f"Precio: ${float(detalle['precio_unitario']):.2f}\n"
                f"Subtotal: ${float(detalle['subtotal']):.2f}\n\n"
            )

        ventana = tk.Toplevel(self.frame)
        ventana.title(f"Detalles de venta #{id_venta}")
        ventana.geometry("450x450")

        lbl = tk.Label(
            ventana,
            text=texto,
            font=("Arial", 11),
            justify="left",
            anchor="w"
        )
        lbl.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

    # -----------------------------------------
    # NAVEGACIÓN
    # -----------------------------------------

    def ir_al_menu(self):
        if self.volver_menu is not None:
            self.volver_menu()