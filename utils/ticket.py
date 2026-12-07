from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

import os
import sys
import subprocess


def generar_ticket(venta, detalles):
    carpeta = "tickets"

    if not os.path.exists(carpeta):
        os.makedirs(carpeta)

    nombre_archivo = (
        f"ticket_{venta['numero_venta']}_"
        f"{str(venta['fecha']).replace('/', '-')}.pdf"
    )

    ruta = os.path.join(carpeta, nombre_archivo)

    ancho = 80 * mm

    altura_base = 115 * mm
    altura_por_producto = 10 * mm

    alto = max(160 * mm, altura_base + (len(detalles) * altura_por_producto))

    # -----------------------------------------
    # Inicialización del documento
    # -----------------------------------------
    pdf = canvas.Canvas(ruta, pagesize=(ancho, alto))

    x = 8 * mm
    y = alto - 10 * mm

    # -----------------------------------------
    # Encabezado
    # -----------------------------------------
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawCentredString(ancho / 2, y, "TIENDA DE ABARROTES")

    y -= 7 * mm
    pdf.setFont("Helvetica", 9)
    pdf.drawString(x, y, f"Venta: #{venta['numero_venta']}")

    y -= 5 * mm
    pdf.drawString(x, y, f"Fecha: {venta['fecha']}")

    y -= 5 * mm
    pdf.drawString(x, y, f"Hora: {venta['hora']}")

    y -= 6 * mm

    # -----------------------------------------
    # Línea separadora
    # -----------------------------------------
    pdf.line(x, y, ancho - x, y)
    y -= 5 * mm

    # -----------------------------------------
    # Encabezado de Productos
    # -----------------------------------------
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(x, y, "Cant. Producto")
    pdf.drawRightString(ancho - x, y, "Importe")
    y -= 5 * mm

    # -----------------------------------------
    # Lista de Productos (Diseño en 2 líneas)
    # -----------------------------------------
    for detalle in detalles:
        if isinstance(detalle, dict):
            nombre = detalle.get("nombre", "")
            cantidad = detalle.get("cantidad", 1)
            subtotal = float(detalle.get("subtotal", 0.0))
            precio_unitario = float(detalle.get("precio_unitario", 0.0))
        else:
            nombre = getattr(detalle, "nombre", "")
            cantidad = getattr(detalle, "cantidad", 1)
            subtotal = float(getattr(detalle, "subtotal", 0.0))
            precio_unitario = float(getattr(detalle, "precio_unitario", 0.0))

        pdf.setFont("Helvetica-Bold", 8)
        pdf.drawString(x, y, nombre[:32])

        y -= 4 * mm

        pdf.setFont("Helvetica", 7.5)
        pdf.drawString(x, y, f"{cantidad} x ${precio_unitario:.2f}")
        pdf.drawRightString(ancho - x, y, f"${subtotal:.2f}")

        y -= 6 * mm

    # -----------------------------------------
    # Totales
    # -----------------------------------------
    y -= 2 * mm
    pdf.line(x, y, ancho - x, y)
    y -= 6 * mm

    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(x, y, "TOTAL:")
    pdf.drawRightString(ancho - x, y, f"${float(venta['total']):.2f}")

    y -= 5 * mm
    pdf.setFont("Helvetica", 9)
    pdf.drawString(x, y, "PAGO:")
    pdf.drawRightString(ancho - x, y, f"${float(venta['pago']):.2f}")

    y -= 5 * mm
    pdf.drawString(x, y, "CAMBIO:")
    pdf.drawRightString(ancho - x, y, f"${float(venta['cambio']):.2f}")

    # -----------------------------------------
    # Mensaje final
    # -----------------------------------------
    y -= 10 * mm
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawCentredString(ancho / 2, y, "GRACIAS POR SU COMPRA")

    pdf.save()

    return os.path.abspath(ruta)


def abrir_ticket(ruta):
    ruta_abs = os.path.abspath(ruta)

    if sys.platform.startswith("win"):
        os.startfile(ruta_abs)
    elif sys.platform == "darwin":
        subprocess.run(["open", ruta_abs])
    else:
        subprocess.run(["xdg-open", ruta_abs])