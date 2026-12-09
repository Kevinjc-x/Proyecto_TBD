from tkinter import ttk


COLORES = {
    "fondo": "#F8FAFC",
    "tarjeta": "#FFFFFF",
    "azul_hielo": "#EFF6FF",
    "azul_suave": "#DBEAFE",
    "azul_borde": "#93C5FD",
    "borde": "#CBD5E1",
    "texto": "#0F172A",
    "texto_suave": "#334155",
    "primario": "#BFDBFE",
    "primario_hover": "#93C5FD",
    "primario_texto": "#0F172A",
    "secundario": "#E2E8F0",
    "secundario_hover": "#CBD5E1",
    "secundario_texto": "#0F172A",
    "peligro": "#FECACA",
    "peligro_hover": "#FCA5A5",
    "peligro_texto": "#0F172A",
    "exito": "#047857",
}

FUENTES = {
    "titulo": ("Segoe UI", 21, "bold"),
    "subtitulo": ("Segoe UI", 11),
    "seccion": ("Segoe UI", 13, "bold"),
    "etiqueta": ("Segoe UI", 11),
    "etiqueta_bold": ("Segoe UI", 11, "bold"),
    "entrada": ("Segoe UI", 11),
    "boton": ("Segoe UI", 10, "bold"),
    "boton_menu": ("Segoe UI", 12, "bold"),
    "total": ("Segoe UI", 17, "bold"),
    "ayuda": ("Segoe UI", 9),
}


def aplicar_estilo_ttk(widget):
    estilo = ttk.Style(widget)
    try:
        estilo.theme_use("clam")
    except Exception:
        pass

    estilo.configure(
        "Treeview",
        background=COLORES["tarjeta"],
        foreground=COLORES["texto"],
        fieldbackground=COLORES["tarjeta"],
        bordercolor=COLORES["borde"],
        rowheight=26,
        font=("Segoe UI", 10),
    )
    estilo.configure(
        "Treeview.Heading",
        background=COLORES["azul_suave"],
        foreground=COLORES["texto"],
        font=("Segoe UI", 10, "bold"),
        relief="flat",
    )
    estilo.map(
        "Treeview.Heading",
        background=[("active", COLORES["azul_borde"])],
    )
    estilo.map(
        "Treeview",
        background=[("selected", COLORES["azul_suave"])],
        foreground=[("selected", COLORES["texto"])],
    )


def estilo_boton(boton, variante="primario"):
    if variante == "primario":
        boton.configure(
            bg=COLORES["primario"],
            fg=COLORES["primario_texto"],
            activebackground=COLORES["primario_hover"],
            activeforeground=COLORES["texto"],
            disabledforeground="#64748B",
            relief="solid",
            bd=1,
            cursor="hand2",
        )
    elif variante == "peligro":
        boton.configure(
            bg=COLORES["peligro"],
            fg=COLORES["peligro_texto"],
            activebackground=COLORES["peligro_hover"],
            activeforeground=COLORES["texto"],
            disabledforeground="#64748B",
            relief="solid",
            bd=1,
            cursor="hand2",
        )
    else:
        boton.configure(
            bg=COLORES["secundario"],
            fg=COLORES["secundario_texto"],
            activebackground=COLORES["secundario_hover"],
            activeforeground=COLORES["texto"],
            disabledforeground="#64748B",
            relief="solid",
            bd=1,
            cursor="hand2",
        )