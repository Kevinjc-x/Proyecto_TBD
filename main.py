import tkinter as tk

from views.ventana_principal import VentanaPrincipal


ventana = tk.Tk()

app = VentanaPrincipal(
    ventana
)

ventana.mainloop()