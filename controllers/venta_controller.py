from datetime import datetime
from decimal import Decimal

from database.producto_dao import (
    buscar_por_codigo,
    buscar_por_id
)
from database.venta_dao import (
    obtener_siguiente_numero_venta,
    registrar_venta
)
from models.carrito import Carrito
from models.venta import Venta
from utils.dinero import calcular_cambio
from utils.sesion import SesionActual


class VentaController:

    def __init__(self):
        self.carrito = Carrito()

    def agregar_por_codigo(self, codigo, cantidad=1):
        producto = buscar_por_codigo(codigo)

        if producto is None:
            raise ValueError(
                "No se encontró un producto activo "
                "con ese código de barras."
            )

        self.carrito.agregar_producto(
            producto,
            cantidad
        )

        return producto

    def obtener_detalles_carrito(self):
        return self.carrito.detalles

    def obtener_total(self):
        return self.carrito.calcular_total()

    def eliminar_producto_carrito(self, id_producto):
        return self.carrito.eliminar_producto(id_producto)

    def modificar_cantidad_carrito(self, id_producto, nueva_cantidad):
        producto = buscar_por_id(id_producto)

        if producto is None:
            raise ValueError("El producto ya no está disponible.")

        try:
            nueva_cantidad = Decimal(str(nueva_cantidad))
        except Exception:
            raise ValueError("La cantidad ingresada no es válida.")

        if nueva_cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        existencia = Decimal(str(producto.existencia))

        if nueva_cantidad > existencia:
            raise ValueError(
                f"No hay suficiente existencia de {producto.nombre}."
            )

        self.carrito.modificar_cantidad(
            id_producto,
            nueva_cantidad
        )

    def calcular_cambio(self, pago):
        total = self.obtener_total()

        cambio = calcular_cambio(
            total,
            pago
        )

        if cambio is None:
            raise ValueError(
                "El pago es insuficiente o no es válido."
            )

        return cambio

    def finalizar_venta(self, pago):
        total = self.obtener_total()

        if not self.carrito.detalles:
            raise ValueError(
                "No hay productos en el carrito."
            )

        try:
            pago = Decimal(str(pago))
        except Exception:
            raise ValueError(
                "El pago ingresado no es válido."
            )

        pago = pago.quantize(Decimal("0.01"))

        cambio = calcular_cambio(
            total,
            pago
        )

        if cambio is None:
            raise ValueError(
                "El pago es insuficiente o no es válido."
            )

        ahora = datetime.now()

        fecha = ahora.strftime("%d/%m/%Y")
        hora = ahora.strftime("%H:%M:%S")

        numero_venta = obtener_siguiente_numero_venta(fecha)

        venta = Venta(
            numero_venta=numero_venta,
            fecha=fecha,
            hora=hora,
            total=total,
            pago=pago,
            cambio=cambio
        )

        id_venta = registrar_venta(
            venta,
            self.carrito.detalles,
            id_usuario=SesionActual.id_usuario()
        )

        detalles = self.carrito.detalles.copy()

        self.carrito.vaciar()

        return {
            "id_venta": id_venta,
            "numero_venta": numero_venta,
            "fecha": fecha,
            "hora": hora,
            "total": total,
            "pago": pago,
            "cambio": cambio,
            "detalles": detalles
        }

    def cancelar_venta(self):
        self.carrito.vaciar()