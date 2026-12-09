import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from database.venta_dao import (
    obtener_ventas_por_fecha,
    obtener_detalles_venta,
    obtener_resumen_dia
)
from utils.estilos import COLORES, FUENTES, estilo_boton


class HistorialView:

    def __init__(self, parent, volver_menu=None):
        self.frame = tk.Frame(parent, bg=COLORES["fondo"])
        self.volver_menu = volver_menu

        self.crear_interfaz()
        self.cargar_dia_actual()

    def crear_interfaz(self):
        titulo = tk.Label(
            self.frame,
            text="🧾 HISTORIAL DE VENTAS",
            font=FUENTES["titulo"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=(18, 12))

        frame_fecha = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_fecha.pack(pady=8)

        lbl_fecha = tk.Label(
            frame_fecha,
            text="📅 Fecha:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        lbl_fecha.pack(side="left", padx=5)

        self.txt_fecha = tk.Entry(
            frame_fecha,
            width=15,
            font=FUENTES["entrada"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1
        )
        self.txt_fecha.pack(side="left", padx=5, ipady=3)

        self.btn_actualizar = tk.Button(
            frame_fecha,
            text="🔄 ACTUALIZAR",
            width=14,
            font=FUENTES["boton"],
            command=self.cargar_historial
        )
        estilo_boton(self.btn_actualizar, "primario")
        self.btn_actualizar.pack(side="left", padx=5)

        self.btn_menu = tk.Button(
            frame_fecha,
            text="↩️ MENÚ",
            width=13,
            font=FUENTES["boton"],
            command=self.ir_al_menu
        )
        estilo_boton(self.btn_menu, "secundario")
        self.btn_menu.pack(side="left", padx=5)

        frame_tabla = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_tabla.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=8
        )

        columnas = ("numero", "hora", "cajero", "total")

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings"
        )

        self.tabla.heading("numero", text="Venta")
        self.tabla.heading("hora", text="Hora")
        self.tabla.heading("cajero", text="Atendió")
        self.tabla.heading("total", text="Total")

        self.tabla.column("numero", width=90, anchor="center")
        self.tabla.column("hora", width=120, anchor="center")
        self.tabla.column("cajero", width=170, anchor="center")
        self.tabla.column("total", width=130, anchor="center")

        self.tabla.pack(fill="both", expand=True)

        self.tabla.bind(
            "<Double-1>",
            lambda event: self.mostrar_detalles()
        )

        frame_resumen = tk.Frame(
            self.frame,
            bg=COLORES["tarjeta"],
            padx=16,
            pady=10,
            highlightbackground=COLORES["borde"],
            highlightthickness=1
        )
        frame_resumen.pack(fill="x", padx=32, pady=8)

        self.lbl_numero_ventas = tk.Label(
            frame_resumen,
            text="📊 Número de ventas: 0",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        self.lbl_numero_ventas.pack(anchor="w")

        self.lbl_total_vendido = tk.Label(
            frame_resumen,
            text="💰 Total vendido: $0.00",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        self.lbl_total_vendido.pack(anchor="w")

        self.lbl_iva_estimado = tk.Label(
            frame_resumen,
            text="🧮 IVA estimado (16%): $0.00",
            font=FUENTES["etiqueta"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto_suave"]
        )
        self.lbl_iva_estimado.pack(anchor="w")

        lbl_productos = tk.Label(
            self.frame,
            text="📦 PRODUCTOS VENDIDOS",
            font=FUENTES["seccion"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        lbl_productos.pack(pady=(8, 4))

        columnas_productos = ("producto", "cantidad")

        self.tabla_productos = ttk.Treeview(
            self.frame,
            columns=columnas_productos,
            show="headings",
            height=5
        )

        self.tabla_productos.heading("producto", text="Producto")
        self.tabla_productos.heading("cantidad", text="Cantidad")

        self.tabla_productos.column("producto", width=300)
        self.tabla_productos.column("cantidad", width=120, anchor="center")

        self.tabla_productos.pack(
            fill="x",
            padx=32,
            pady=(0, 16)
        )

    def cargar_dia_actual(self):
        fecha = datetime.now().strftime("%d/%m/%Y")
        self.txt_fecha.delete(0, tk.END)
        self.txt_fecha.insert(0, fecha)
        self.cargar_historial()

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
                        venta["cajero"],
                        f"${float(venta['total']):.2f}"
                    )
                )

            self.lbl_numero_ventas.config(
                text=f"📊 Número de ventas: {resumen['numero_ventas']}"
            )

            self.lbl_total_vendido.config(
                text=f"💰 Total vendido: ${float(resumen['total_vendido']):.2f}"
            )

            self.lbl_iva_estimado.config(
                text=f"🧮 IVA estimado (16%): ${float(resumen['iva_estimado']):.2f}"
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
                f"• {detalle['nombre']}\n"
                f"  Cantidad: {detalle['cantidad']}  |  "
                f"Precio: ${float(detalle['precio_unitario']):.2f}  |  "
                f"Subtotal: ${float(detalle['subtotal']):.2f}\n\n"
            )

        ventana = tk.Toplevel(self.frame)
        ventana.title(f"🧾 Detalles de venta #{id_venta}")
        ventana.geometry("460x440")
        ventana.configure(bg=COLORES["tarjeta"])

        lbl = tk.Label(
            ventana,
            text=texto,
            font=FUENTES["etiqueta"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"],
            justify="left",
            anchor="nw"
        )
        lbl.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

    def ir_al_menu(self):
        if self.volver_menu is not None:
            self.volver_menu()