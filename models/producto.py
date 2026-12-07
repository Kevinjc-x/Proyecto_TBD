class Producto:

    def __init__(
        self,
        id_producto=None,
        codigo_barras="",
        nombre="",
        precio=0.0,
        tipo_venta="PIEZA",
        existencia=0.0,
        activo=1
    ):
        self.id_producto = id_producto
        self.codigo_barras = codigo_barras
        self.nombre = nombre
        self.precio = precio
        self.tipo_venta = tipo_venta
        self.existencia = existencia
        self.activo = activo