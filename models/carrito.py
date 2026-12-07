from decimal import Decimal
from models.detalle_venta import DetalleVenta


class Carrito:

    def __init__(self):
        self.detalles = []

    def agregar_producto(self, producto, cantidad):
        cantidad = Decimal(str(cantidad))

        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        existencia = Decimal(str(producto.existencia))

        for detalle in self.detalles:
            if detalle.id_producto == producto.id_producto:
                nueva_cantidad = detalle.cantidad + cantidad

                if nueva_cantidad > existencia:
                    raise ValueError(
                        f"No hay suficiente existencia de {producto.nombre}."
                    )

                detalle.cantidad = nueva_cantidad
                return

        if cantidad > existencia:
            raise ValueError(
                f"No hay suficiente existencia de {producto.nombre}."
            )

        detalle = DetalleVenta(
            producto.id_producto,
            producto.nombre,
            cantidad,
            producto.precio
        )

        self.detalles.append(detalle)

    def calcular_total(self):
        total = Decimal("0.00")

        for detalle in self.detalles:
            total += detalle.subtotal

        return total.quantize(Decimal("0.01"))

    def eliminar_producto(self, id_producto):
        try:
            id_producto = int(id_producto)
        except (ValueError, TypeError):
            pass

        for detalle in self.detalles:
            if detalle.id_producto == id_producto:
                self.detalles.remove(detalle)
                return True
                
        return False

    def modificar_cantidad(self, id_producto, nueva_cantidad):
        # Aseguramos que el ID sea entero
        try:
            id_producto = int(id_producto)
        except (ValueError, TypeError):
            pass

        nueva_cantidad = Decimal(str(nueva_cantidad))

        if nueva_cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        # Indentación corregida a 8 espacios
        for detalle in self.detalles:
            if detalle.id_producto == id_producto:
                detalle.cantidad = nueva_cantidad
                return True

        return False

    def vaciar(self):
        self.detalles.clear()