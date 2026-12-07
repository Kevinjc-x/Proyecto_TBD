import tkinter as tk

from views.venta_view import VentaView
from views.historial_view import HistorialView


class VentanaPrincipal:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Tienda de Abarrotes")
        self.ventana.geometry("800x600")
        self.ventana.minsize(700, 500)

        self.crear_interfaz()

    # -----------------------------------------
    # MENÚ PRINCIPAL
    # -----------------------------------------

    def crear_interfaz(self):
        self.frame_principal = tk.Frame(self.ventana)
        self.frame_principal.pack(fill="both", expand=True)

        titulo = tk.Label(
            self.frame_principal,
            text="TIENDA DE ABARROTES",
            font=("Arial", 24, "bold")
        )
        titulo.pack(pady=(50, 40))

        boton_ventas = tk.Button(
            self.frame_principal,
            text="VENTAS",
            width=25,
            height=2,
            font=("Arial", 14),
            command=self.abrir_ventas
        )
        boton_ventas.pack(pady=10)

        boton_productos = tk.Button(
            self.frame_principal,
            text="PRODUCTOS",
            width=25,
            height=2,
            font=("Arial", 14),
            command=self.abrir_productos
        )
        boton_productos.pack(pady=10)

        boton_historial = tk.Button(
            self.frame_principal,
            text="HISTORIAL",
            width=25,
            height=2,
            font=("Arial", 14),
            command=self.abrir_historial
        )
        boton_historial.pack(pady=10)

        boton_salir = tk.Button(
            self.frame_principal,
            text="SALIR",
            width=25,
            height=2,
            font=("Arial", 14),
            command=self.ventana.destroy
        )
        boton_salir.pack(pady=10)

    # -----------------------------------------
    # LIMPIAR VENTANA
    # -----------------------------------------

    def limpiar_ventana(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def mostrar_menu(self):
        self.limpiar_ventana()
        self.crear_interfaz()

    # -----------------------------------------
    # VENTAS
    # -----------------------------------------

    def abrir_ventas(self):
        self.limpiar_ventana()
        from controllers.venta_controller import VentaController

        controller = VentaController()
        vista = VentaView(
            self.ventana,
            controller,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)

    # -----------------------------------------
    # PRODUCTOS
    # -----------------------------------------

    def abrir_productos(self):
        self.limpiar_ventana()
        from views.productos_view import ProductosView

        vista = ProductosView(
            self.ventana,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)

    # -----------------------------------------
    # HISTORIAL
    # -----------------------------------------

    def abrir_historial(self):
        self.limpiar_ventana()
        vista = HistorialView(
            self.ventana,
            self.mostrar_menu
        )
        vista.frame.pack(fill="both", expand=True)


if __name__ == "__main__":
    ventana = tk.Tk()
    app = VentanaPrincipal(ventana)
    ventana.mainloop()