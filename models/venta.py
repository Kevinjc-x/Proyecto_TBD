from decimal import Decimal


class Venta:

    def __init__(
        self,
        id_venta=None,
        numero_venta=None,
        fecha="",
        hora="",
        total=Decimal("0.00"),
        pago=Decimal("0.00"),
        cambio=Decimal("0.00")
    ):
        self.id_venta = id_venta
        self.numero_venta = numero_venta
        self.fecha = fecha
        self.hora = hora
        self.total = total
        self.pago = pago
        self.cambio = cambio