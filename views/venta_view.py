import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox

from controllers.venta_controller import VentaController
from database.database import crear_tablas
from utils.estilos import COLORES, FUENTES, estilo_boton
from utils.ticket import (
    generar_ticket,
    abrir_ticket
)


class VentaView:

    def __init__(self, parent, controller, volver_menu=None):
        self.controller = controller
        self.volver_menu = volver_menu
        self.frame = tk.Frame(parent, bg=COLORES["fondo"])
        self.crear_interfaz()

    def crear_interfaz(self):
        titulo = tk.Label(
            self.frame,
            text="🛒 REALIZAR VENTA",
            font=FUENTES["titulo"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=(18, 16))

        frame_codigo = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_codigo.pack(pady=8)

        etiqueta_codigo = tk.Label(
            frame_codigo,
            text="🏷️ Código de barras:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        etiqueta_codigo.pack(side="left", padx=5)

        self.txt_codigo = tk.Entry(
            frame_codigo,
            width=28,
            font=FUENTES["entrada"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1
        )
        self.txt_codigo.pack(side="left", padx=5, ipady=3)
        self.txt_codigo.bind(
            "<Return>",
            lambda event: self.agregar_producto()
        )

        etiqueta_cantidad = tk.Label(
            frame_codigo,
            text="🔢 Cantidad:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        etiqueta_cantidad.pack(
            side="left",
            padx=(15, 5)
        )

        self.txt_cantidad = tk.Entry(
            frame_codigo,
            width=10,
            font=FUENTES["entrada"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1
        )
        self.txt_cantidad.insert(0, "1")
        self.txt_cantidad.pack(side="left", padx=5, ipady=3)
        self.txt_cantidad.bind(
            "<Return>",
            lambda event: self.agregar_producto()
        )

        self.btn_agregar = tk.Button(
            frame_codigo,
            text="➕ AGREGAR",
            width=13,
            font=FUENTES["boton"],
            command=self.agregar_producto
        )
        estilo_boton(self.btn_agregar, "primario")
        self.btn_agregar.pack(side="left", padx=6)

        frame_tabla = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_tabla.pack(fill="both", expand=True, padx=28, pady=12)

        columnas = ("producto", "cantidad", "precio", "subtotal")
        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings"
        )

        self.tabla.heading("producto", text="Producto")
        self.tabla.heading("cantidad", text="Cantidad")
        self.tabla.heading("precio", text="Precio")
        self.tabla.heading("subtotal", text="Subtotal")

        self.tabla.column("producto", width=300)
        self.tabla.column("cantidad", width=100, anchor="center")
        self.tabla.column("precio", width=120, anchor="center")
        self.tabla.column("subtotal", width=120, anchor="center")

        self.tabla.pack(fill="both", expand=True)

        self.tabla.bind("<Double-1>", lambda event: self.modificar_cantidad())

        self.lbl_total = tk.Label(
            self.frame,
            text="💰 TOTAL: $0.00",
            font=FUENTES["total"],
            bg=COLORES["azul_hielo"],
            fg=COLORES["texto"],
            padx=16,
            pady=6
        )
        self.lbl_total.pack(anchor="e", padx=32, pady=6)

        frame_pago = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_pago.pack(pady=8)

        lbl_pago = tk.Label(
            frame_pago,
            text="💵 Pago:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        lbl_pago.pack(side="left", padx=5)

        self.txt_pago = tk.Entry(
            frame_pago,
            width=15,
            font=FUENTES["entrada"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1
        )
        self.txt_pago.pack(side="left", padx=10, ipady=3)

        self.lbl_cambio = tk.Label(
            frame_pago,
            text="🪙 Cambio: $0.00",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        self.lbl_cambio.pack(side="left", padx=20)

        frame_botones = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_botones.pack(pady=14)

        self.btn_eliminar = tk.Button(
            frame_botones,
            text="🗑️ ELIMINAR",
            width=15,
            height=2,
            font=FUENTES["boton"],
            command=self.eliminar_producto
        )
        estilo_boton(self.btn_eliminar, "peligro")
        self.btn_eliminar.pack(side="left", padx=4)

        self.btn_modificar = tk.Button(
            frame_botones,
            text="✏️ CANTIDAD",
            width=15,
            height=2,
            font=FUENTES["boton"],
            command=self.modificar_cantidad
        )
        estilo_boton(self.btn_modificar, "secundario")
        self.btn_modificar.pack(side="left", padx=4)

        self.btn_finalizar = tk.Button(
            frame_botones,
            text="✅ FINALIZAR VENTA",
            width=18,
            height=2,
            font=FUENTES["boton"],
            command=self.finalizar_venta
        )
        estilo_boton(self.btn_finalizar, "primario")
        self.btn_finalizar.pack(side="left", padx=4)

        self.btn_cancelar = tk.Button(
            frame_botones,
            text="✖️ CANCELAR",
            width=13,
            height=2,
            font=FUENTES["boton"],
            command=self.cancelar_venta
        )
        estilo_boton(self.btn_cancelar, "peligro")
        self.btn_cancelar.pack(side="left", padx=4)

        self.btn_menu = tk.Button(
            frame_botones,
            text="↩️ MENÚ",
            width=13,
            height=2,
            font=FUENTES["boton"],
            command=self.ir_al_menu
        )
        estilo_boton(self.btn_menu, "secundario")
        self.btn_menu.pack(side="left", padx=4)

        self.txt_codigo.focus()

    def agregar_producto(self):
        codigo = self.txt_codigo.get().strip()

        if not codigo:
            return

        try:
            cantidad = float(self.txt_cantidad.get())

            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor que cero.")

            self.controller.agregar_por_codigo(codigo, cantidad)

            self.actualizar_tabla()
            self.actualizar_total()

            self.txt_codigo.delete(0, tk.END)
            self.txt_cantidad.delete(0, tk.END)
            self.txt_cantidad.insert(0, "1")

            self.txt_codigo.focus()

        except ValueError as e:
            messagebox.showwarning("Atención", str(e))

    def actualizar_tabla(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        detalles = self.controller.obtener_detalles_carrito()

        for detalle in detalles:
            precio = getattr(
                detalle,
                "precio_unitario",
                getattr(detalle, "precio", 0)
            )

            self.tabla.insert(
                "",
                tk.END,
                iid=str(detalle.id_producto),
                values=(
                    detalle.nombre,
                    detalle.cantidad,
                    f"${precio:.2f}",
                    f"${detalle.subtotal:.2f}"
                )
            )

    def actualizar_total(self):
        total = self.controller.obtener_total()
        self.lbl_total.config(text=f"💰 TOTAL: ${total:.2f}")

    def eliminar_producto(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atención",
                "Por favor, selecciona un producto de la tabla para eliminar."
            )
            return

        fila = seleccion[0]
        id_producto = int(fila)

        self.controller.eliminar_producto_carrito(id_producto)

        self.actualizar_tabla()
        self.actualizar_total()

    def modificar_cantidad(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Modificar cantidad",
                "Selecciona un producto."
            )
            return

        fila = seleccion[0]
        id_producto = int(fila)

        detalles = self.controller.obtener_detalles_carrito()
        detalle_seleccionado = None

        for detalle in detalles:
            if detalle.id_producto == id_producto:
                detalle_seleccionado = detalle
                break

        if detalle_seleccionado is None:
            messagebox.showerror(
                "Error",
                "No se encontró el producto."
            )
            return

        ventana = tk.Toplevel(self.frame)
        ventana.title("✏️ Modificar cantidad")
        ventana.geometry("400x230")
        ventana.configure(bg=COLORES["tarjeta"])
        ventana.resizable(False, False)

        titulo = tk.Label(
            ventana,
            text="✏️ MODIFICAR CANTIDAD",
            font=FUENTES["seccion"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=15)

        etiqueta_producto = tk.Label(
            ventana,
            text=f"Producto: {detalle_seleccionado.nombre}",
            font=FUENTES["etiqueta"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        etiqueta_producto.pack(pady=5)

        frame_cantidad = tk.Frame(ventana, bg=COLORES["tarjeta"])
        frame_cantidad.pack(pady=10)

        etiqueta_cantidad = tk.Label(
            frame_cantidad,
            text="Nueva cantidad:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        etiqueta_cantidad.pack(side="left", padx=5)

        txt_cantidad = tk.Entry(
            frame_cantidad,
            width=12,
            font=FUENTES["entrada"],
            bg=COLORES["azul_hielo"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1
        )
        txt_cantidad.insert(0, str(detalle_seleccionado.cantidad))
        txt_cantidad.pack(side="left", padx=5)

        def guardar():
            try:
                nueva_cantidad = float(txt_cantidad.get())

                self.controller.modificar_cantidad_carrito(
                    id_producto,
                    nueva_cantidad
                )

                self.actualizar_tabla()
                self.actualizar_total()
                ventana.destroy()

            except ValueError as e:
                messagebox.showerror(
                    "Cantidad no válida",
                    str(e)
                )

        frame_botones_modal = tk.Frame(ventana, bg=COLORES["tarjeta"])
        frame_botones_modal.pack(pady=15)

        boton_guardar = tk.Button(
            frame_botones_modal,
            text="💾 GUARDAR",
            width=13,
            font=FUENTES["boton"],
            command=guardar
        )
        estilo_boton(boton_guardar, "primario")
        boton_guardar.pack(side="left", padx=5)

        boton_cancelar = tk.Button(
            frame_botones_modal,
            text="✖️ CANCELAR",
            width=13,
            font=FUENTES["boton"],
            command=ventana.destroy
        )
        estilo_boton(boton_cancelar, "secundario")
        boton_cancelar.pack(side="left", padx=5)

        txt_cantidad.focus()
        txt_cantidad.select_range(0, tk.END)

    def finalizar_venta(self):
        pago_str = self.txt_pago.get().strip()

        if not pago_str:
            messagebox.showwarning(
                "Atención",
                "Ingresa el monto de pago."
            )
            return

        try:
            pago = float(pago_str)

            resultado = self.controller.finalizar_venta(pago)

            ruta_ticket = generar_ticket(
                resultado,
                resultado["detalles"]
            )
            abrir_ticket(ruta_ticket)

            self.lbl_cambio.config(
                text=f"🪙 Cambio: ${resultado['cambio']:.2f}"
            )

            messagebox.showinfo(
                "Venta Exitosa",
                f"Venta #{resultado['numero_venta']} registrada correctamente.\n\n"
                f"Ticket generado."
            )

            self.actualizar_tabla()
            self.actualizar_total()
            self.txt_pago.delete(0, tk.END)
            self.txt_codigo.focus()

        except ValueError as e:
            messagebox.showerror(
                "Error al finalizar venta",
                str(e)
            )

        except Exception as e:
            messagebox.showerror(
                "Error",
                "La venta fue registrada, pero ocurrió un problema al "
                f"generar el ticket.\n\nDetalle: {e}"
            )

    def cancelar_venta(self):
        if messagebox.askyesno("Confirmar", "¿Deseas cancelar la venta actual?"):
            self.controller.cancelar_venta()
            self.actualizar_tabla()
            self.actualizar_total()
            self.txt_pago.delete(0, tk.END)
            self.lbl_cambio.config(text="🪙 Cambio: $0.00")
            self.txt_codigo.focus()

    def ir_al_menu(self):
        if self.volver_menu is not None:
            self.volver_menu()


if __name__ == "__main__":
    crear_tablas()

    ventana = tk.Tk()
    ventana.title("Tienda de Abarrotes - Ventas")
    ventana.geometry("900x650")

    controller = VentaController()
    vista = VentaView(ventana, controller)
    vista.frame.pack(fill="both", expand=True)

    ventana.mainloop()