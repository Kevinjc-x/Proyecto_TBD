from decimal import Decimal


class DetalleVenta:

    def __init__(
        self,
        id_producto,
        nombre,
        cantidad,
        precio_unitario
    ):
        self.id_producto = id_producto
        self.nombre = nombre
        self.cantidad = Decimal(str(cantidad))
        self.precio_unitario = Decimal(str(precio_unitario))

    @property
    def subtotal(self):
        return (
            self.cantidad * self.precio_unitario
        ).quantize(Decimal("0.01"))