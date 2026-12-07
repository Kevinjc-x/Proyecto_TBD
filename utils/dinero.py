from decimal import Decimal, InvalidOperation


def convertir_dinero(valor):
    try:
        dinero = Decimal(str(valor))

        if dinero < 0:
            return None

        return dinero.quantize(Decimal("0.01"))

    except (InvalidOperation, ValueError, TypeError):
        return None


def calcular_cambio(total, pago):
    total = convertir_dinero(total)
    pago = convertir_dinero(pago)

    if total is None or pago is None:
        return None

    if pago < total:
        return None

    return (pago - total).quantize(Decimal("0.01"))