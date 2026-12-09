import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from database.database import conectar
from database.producto_dao import (
    actualizar_producto,
    dar_de_baja,
    reactivar_producto as dao_reactivar_producto,
    agregar_existencia as dao_agregar_existencia,
    listar_productos_inactivos,
    guardar_producto,
    buscar_por_codigo
)
from models.producto import Producto
from utils.estilos import COLORES, FUENTES, estilo_boton
from utils.sesion import SesionActual


class ProductosView:

    def __init__(self, parent, volver_menu=None):
        self.volver_menu = volver_menu
        self.puede_editar = SesionActual.tiene_permiso("productos_editar")
        self.frame = tk.Frame(parent, bg=COLORES["fondo"])
        self.crear_interfaz()
        self.cargar_productos()

    def crear_interfaz(self):
        titulo = tk.Label(
            self.frame,
            text="📦 PRODUCTOS E INVENTARIO",
            font=FUENTES["titulo"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=(18, 6))

        if not self.puede_editar:
            aviso = tk.Label(
                self.frame,
                text="🔒 Modo solo lectura: tu rol no tiene permiso para modificar inventario.",
                font=FUENTES["etiqueta"],
                bg=COLORES["azul_hielo"],
                fg=COLORES["texto"],
                padx=12,
                pady=4
            )
            aviso.pack(pady=(0, 8))

        estado_edicion = "normal" if self.puede_editar else "disabled"

        frame_botones = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_botones.pack(pady=8)

        botones_cfg = [
            ("➕ NUEVO", estado_edicion, self.nuevo_producto, "primario", 13),
            ("🔄 ACTUALIZAR", "normal", self.cargar_productos, "secundario", 13),
            ("✏️ EDITAR", estado_edicion, self.editar_producto, "secundario", 12),
            ("📥 EXISTENCIA", estado_edicion, self.agregar_existencia, "primario", 14),
            ("🗑️ DAR BAJA", estado_edicion, self.dar_de_baja_producto, "peligro", 13),
            ("♻️ REACTIVAR", estado_edicion, self.reactivar_producto, "secundario", 13),
            ("↩️ MENÚ", "normal", self.ir_al_menu, "secundario", 12),
        ]

        for texto, estado, cmd, var, ancho in botones_cfg:
            btn = tk.Button(
                frame_botones,
                text=texto,
                width=ancho,
                font=FUENTES["boton"],
                state=estado,
                command=cmd
            )
            estilo_boton(btn, var)
            btn.pack(side="left", padx=4, pady=3)

        frame_tabla = tk.Frame(self.frame, bg=COLORES["fondo"])
        frame_tabla.pack(fill="both", expand=True, padx=25, pady=12)

        columnas = ("id", "codigo", "nombre", "precio", "tipo", "existencia", "estado_stock")

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings"
        )

        self.tabla.heading("id", text="ID")
        self.tabla.heading("codigo", text="Código de barras")
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("precio", text="Precio")
        self.tabla.heading("tipo", text="Tipo venta")
        self.tabla.heading("existencia", text="Existencia")
        self.tabla.heading("estado_stock", text="Nivel stock")

        self.tabla.column("id", width=55, anchor="center")
        self.tabla.column("codigo", width=140, anchor="center")
        self.tabla.column("nombre", width=230)
        self.tabla.column("precio", width=95, anchor="center")
        self.tabla.column("tipo", width=100, anchor="center")
        self.tabla.column("existencia", width=95, anchor="center")
        self.tabla.column("estado_stock", width=105, anchor="center")

        scrollbar = ttk.Scrollbar(
            frame_tabla,
            orient="vertical",
            command=self.tabla.yview
        )

        self.tabla.configure(yscrollcommand=scrollbar.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def cargar_productos(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        conexion = conectar()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                SELECT
                    id_producto,
                    codigo_barras,
                    nombre,
                    precio,
                    tipo_venta,
                    existencia,
                    clasificar_stock(existencia) AS nivel_stock
                FROM productos
                WHERE activo = 1
                ORDER BY nombre
            """)
            filas = cursor.fetchall()

            for fila in filas:
                self.tabla.insert(
                    "",
                    tk.END,
                    iid=str(fila[0]),
                    values=(
                        fila[0],
                        fila[1],
                        fila[2],
                        f"${float(fila[3]):.2f}",
                        fila[4],
                        fila[5],
                        fila[6]
                    )
                )
        finally:
            conexion.close()

    def obtener_seleccionado(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona un producto.")
            return None

        return int(seleccion[0])

    def _verificar_permiso_edicion(self):
        if not self.puede_editar:
            messagebox.showwarning(
                "Permiso denegado",
                "Tu rol no tiene autorización para modificar productos."
            )
            return False
        return True

    def editar_producto(self):
        if not self._verificar_permiso_edicion():
            return

        id_producto = self.obtener_seleccionado()
        if id_producto is None:
            return

        fila = self.tabla.item(str(id_producto), "values")

        ventana = tk.Toplevel(self.frame)
        ventana.title("✏️ Editar producto")
        ventana.geometry("450x360")
        ventana.configure(bg=COLORES["tarjeta"])

        campos = [
            ("Código de barras", fila[1]),
            ("Nombre", fila[2]),
            ("Precio", fila[3].replace("$", "")),
            ("Tipo de venta", fila[4])
        ]

        entradas = []

        for texto, valor in campos:
            tk.Label(
                ventana,
                text=texto,
                font=FUENTES["etiqueta_bold"],
                bg=COLORES["tarjeta"],
                fg=COLORES["texto"]
            ).pack(pady=(10, 2))
            entrada = tk.Entry(
                ventana,
                width=35,
                font=FUENTES["entrada"],
                bg=COLORES["azul_hielo"],
                fg=COLORES["texto"],
                relief="solid",
                bd=1
            )
            entrada.insert(0, valor)
            entrada.pack()
            entradas.append(entrada)

        def guardar():
            try:
                codigo = entradas[0].get().strip()
                nombre = entradas[1].get().strip()
                precio = float(entradas[2].get())
                tipo = entradas[3].get().strip()

                if not codigo or not nombre:
                    raise ValueError("Código y nombre son obligatorios.")

                if precio <= 0:
                    raise ValueError("El precio debe ser mayor que cero.")

                producto = Producto(
                    id_producto=id_producto,
                    codigo_barras=codigo,
                    nombre=nombre,
                    precio=precio,
                    tipo_venta=tipo
                )

                filas_modificadas = actualizar_producto(producto)

                if filas_modificadas == 0:
                    raise ValueError("No se pudo modificar el producto.")

                ventana.destroy()
                self.cargar_productos()
                messagebox.showinfo("Éxito", "Producto actualizado correctamente.")

            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Código duplicado o datos inválidos en BD.")
            except ValueError as e:
                messagebox.showwarning("Datos inválidos", str(e))

        btn_g = tk.Button(ventana, text="💾 GUARDAR", width=15, font=FUENTES["boton"], command=guardar)
        estilo_boton(btn_g, "primario")
        btn_g.pack(pady=20)

    def agregar_existencia(self):
        if not self._verificar_permiso_edicion():
            return

        id_producto = self.obtener_seleccionado()
        if id_producto is None:
            return

        ventana = tk.Toplevel(self.frame)
        ventana.title("📥 Agregar existencia")
        ventana.geometry("350x190")
        ventana.configure(bg=COLORES["tarjeta"])

        tk.Label(
            ventana,
            text="Cantidad a agregar:",
            font=FUENTES["etiqueta_bold"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        ).pack(pady=(20, 6))

        entrada = tk.Entry(
            ventana,
            width=15,
            font=FUENTES["entrada"],
            bg=COLORES["azul_hielo"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1
        )
        entrada.pack()

        def guardar():
            try:
                cantidad = float(entrada.get())

                if cantidad <= 0:
                    raise ValueError("La cantidad debe ser mayor que cero.")

                filas = dao_agregar_existencia(id_producto, cantidad)

                if filas == 0:
                    raise ValueError("No se pudo actualizar la existencia.")

                ventana.destroy()
                self.cargar_productos()
                messagebox.showinfo("Éxito", "Existencia actualizada correctamente.")

            except ValueError as e:
                messagebox.showwarning("Cantidad inválida", str(e))

        btn_a = tk.Button(ventana, text="✅ AGREGAR", width=15, font=FUENTES["boton"], command=guardar)
        estilo_boton(btn_a, "primario")
        btn_a.pack(pady=15)

    def dar_de_baja_producto(self):
        if not self._verificar_permiso_edicion():
            return

        id_producto = self.obtener_seleccionado()
        if id_producto is None:
            return

        confirmar = messagebox.askyesno(
            "Confirmar",
            "¿Deseas dar de baja este producto?"
        )
        if not confirmar:
            return

        filas = dar_de_baja(id_producto)

        if filas == 0:
            messagebox.showwarning("Atención", "No se pudo dar de baja el producto.")
            return

        self.cargar_productos()
        messagebox.showinfo("Éxito", "Producto dado de baja correctamente.")

    def reactivar_producto(self):
        if not self._verificar_permiso_edicion():
            return

        productos = listar_productos_inactivos()

        if not productos:
            messagebox.showinfo("Productos inactivos", "No hay productos dados de baja.")
            return

        ventana = tk.Toplevel(self.frame)
        ventana.title("♻️ Productos dados de baja")
        ventana.geometry("850x500")
        ventana.configure(bg=COLORES["fondo"])
        ventana.resizable(False, False)

        titulo = tk.Label(
            ventana,
            text="♻️ PRODUCTOS DADOS DE BAJA",
            font=FUENTES["seccion"],
            bg=COLORES["fondo"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=15)

        columnas = ("id", "codigo", "nombre", "precio", "tipo", "existencia")
        tabla = ttk.Treeview(ventana, columns=columnas, show="headings")

        tabla.heading("id", text="ID")
        tabla.heading("codigo", text="Código")
        tabla.heading("nombre", text="Nombre")
        tabla.heading("precio", text="Precio")
        tabla.heading("tipo", text="Tipo")
        tabla.heading("existencia", text="Existencia")

        tabla.column("id", width=50, anchor="center")
        tabla.column("codigo", width=130, anchor="center")
        tabla.column("nombre", width=250)
        tabla.column("precio", width=100, anchor="center")
        tabla.column("tipo", width=100, anchor="center")
        tabla.column("existencia", width=100, anchor="center")

        tabla.pack(fill="both", expand=True, padx=20, pady=10)

        for producto in productos:
            tabla.insert(
                "",
                tk.END,
                iid=str(producto.id_producto),
                values=(
                    producto.id_producto,
                    producto.codigo_barras,
                    producto.nombre,
                    f"${float(producto.precio):.2f}",
                    producto.tipo_venta,
                    producto.existencia
                )
            )

        def reactivar():
            seleccion = tabla.selection()

            if not seleccion:
                messagebox.showwarning("Atención", "Selecciona un producto.")
                return

            id_producto = int(seleccion[0])

            confirmar = messagebox.askyesno(
                "Confirmar",
                "¿Deseas reactivar este producto?"
            )
            if not confirmar:
                return

            filas = dao_reactivar_producto(id_producto)

            if filas == 0:
                messagebox.showwarning("Atención", "No se pudo reactivar el producto.")
                return

            ventana.destroy()
            self.cargar_productos()
            messagebox.showinfo("Éxito", "Producto reactivado correctamente.")

        boton = tk.Button(
            ventana,
            text="♻️ REACTIVAR PRODUCTO",
            width=22,
            height=2,
            font=FUENTES["boton"],
            command=reactivar
        )
        estilo_boton(boton, "primario")
        boton.pack(pady=15)

    def nuevo_producto(self):
        if not self._verificar_permiso_edicion():
            return

        ventana = tk.Toplevel(self.frame)
        ventana.title("➕ Registrar producto")
        ventana.geometry("450x500")
        ventana.configure(bg=COLORES["tarjeta"])
        ventana.resizable(False, False)

        titulo = tk.Label(
            ventana,
            text="➕ REGISTRAR PRODUCTO",
            font=FUENTES["seccion"],
            bg=COLORES["tarjeta"],
            fg=COLORES["texto"]
        )
        titulo.pack(pady=18)

        tk.Label(ventana, text="Código de barras:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(5, 2))
        txt_codigo = tk.Entry(ventana, width=35, font=FUENTES["entrada"], bg=COLORES["azul_hielo"], fg=COLORES["texto"], relief="solid", bd=1)
        txt_codigo.pack()

        tk.Label(ventana, text="Nombre:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(10, 2))
        txt_nombre = tk.Entry(ventana, width=35, font=FUENTES["entrada"], bg=COLORES["azul_hielo"], fg=COLORES["texto"], relief="solid", bd=1)
        txt_nombre.pack()

        tk.Label(ventana, text="Precio de venta:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(10, 2))
        txt_precio = tk.Entry(ventana, width=35, font=FUENTES["entrada"], bg=COLORES["azul_hielo"], fg=COLORES["texto"], relief="solid", bd=1)
        txt_precio.pack()

        tk.Label(ventana, text="Tipo de venta:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(10, 2))
        combo_tipo = ttk.Combobox(
            ventana,
            values=("pieza", "peso"),
            state="readonly",
            width=32,
            font=FUENTES["entrada"]
        )
        combo_tipo.current(0)
        combo_tipo.pack()

        tk.Label(ventana, text="Existencia inicial:", font=FUENTES["etiqueta_bold"], bg=COLORES["tarjeta"], fg=COLORES["texto"]).pack(pady=(10, 2))
        txt_existencia = tk.Entry(ventana, width=35, font=FUENTES["entrada"], bg=COLORES["azul_hielo"], fg=COLORES["texto"], relief="solid", bd=1)
        txt_existencia.insert(0, "0")
        txt_existencia.pack()

        def guardar():
            try:
                codigo = txt_codigo.get().strip()
                nombre = txt_nombre.get().strip()

                if not codigo:
                    raise ValueError("El código de barras es obligatorio.")

                if not nombre:
                    raise ValueError("El nombre del producto es obligatorio.")

                try:
                    precio = float(txt_precio.get())
                except ValueError:
                    raise ValueError("El precio no es válido.")

                if precio <= 0:
                    raise ValueError("El precio debe ser mayor que cero.")

                try:
                    existencia = float(txt_existencia.get())
                except ValueError:
                    raise ValueError("La existencia no es válida.")

                if existencia < 0:
                    raise ValueError("La existencia no puede ser negativa.")

                tipo_venta = combo_tipo.get()

                producto_existente = buscar_por_codigo(codigo)

                if producto_existente is not None:
                    raise ValueError("Ya existe un producto con ese código de barras.")

                producto = Producto(
                    codigo_barras=codigo,
                    nombre=nombre,
                    precio=precio,
                    tipo_venta=tipo_venta,
                    existencia=existencia,
                    activo=1
                )

                guardar_producto(producto)

                ventana.destroy()
                self.cargar_productos()
                messagebox.showinfo("Éxito", "Producto registrado correctamente.")

            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Ese código de barras ya está registrado en la BD.")
            except ValueError as e:
                messagebox.showwarning("Datos inválidos", str(e))

        boton_guardar = tk.Button(
            ventana,
            text="💾 GUARDAR",
            width=15,
            height=2,
            font=FUENTES["boton"],
            command=guardar
        )
        estilo_boton(boton_guardar, "primario")
        boton_guardar.pack(pady=22)

    def ir_al_menu(self):
        if self.volver_menu is not None:
            self.volver_menu()