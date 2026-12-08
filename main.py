import tkinter as tk

from database.database import crear_tablas
from views.ventana_principal import VentanaPrincipal


def main():
    crear_tablas()

    ventana = tk.Tk()
    VentanaPrincipal(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()