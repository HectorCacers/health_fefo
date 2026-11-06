# Lógica FEFO pura (sin dependencias de Tryton/base de datos)


def ordenar_lotes_fefo(lotes, fecha_hoy):
    """
    Ordena lotes para FEFO.
    lotes: lista de tuplas (lote_id, fecha_vencimiento, cantidad)
    fecha_hoy: fecha comparable (date)
    Reglas:
    a) Excluye los lotes con fecha_vencimiento < fecha_hoy (vencidos)
    b) Excluye los lotes con cantidad <= 0
    c) Ordena los restantes por fecha_vencimiento ascendente. Si empate, por lote_id ascendente
    d) Lotes con fecha_vencimiento None van al final, ordenados por lote_id, marcados sin_fecha=True
    Devuelve: lista de tuplas (lote_id, fecha_vencimiento, cantidad, sin_fecha)
    """
    resultado = []
    sin_fecha = []

    for lote in lotes:
        if not lote or len(lote) < 3:
            continue
        lote_id = lote[0]
        fecha_vencimiento = lote[1]
        cantidad = lote[2]

        if cantidad is None or cantidad <= 0:
            continue
        if fecha_vencimiento is None:
            sin_fecha.append((lote_id, fecha_vencimiento, cantidad, True))
            continue
        # excluir vencidos
        try:
            if fecha_vencimiento < fecha_hoy:
                continue
        except Exception:
            # si no se puede comparar, ser conservador y excluir si claramente menor
            continue
        resultado.append((lote_id, fecha_vencimiento, cantidad, False))

    # ordenar por fecha asc, luego por lote_id
    resultado.sort(key=lambda x: (x[1], x[0]))
    sin_fecha.sort(key=lambda x: x[0])
    return resultado + sin_fecha


def seleccionar_lotes(lotes_ordenados, cantidad_requerida):
    """
    Recorre lotes_ordenados y asigna hasta cubrir cantidad_requerida.
    lotes_ordenados: lista como la devuelta por ordenar_lotes_fefo
    Devuelve (asignaciones, faltante) donde asignaciones = [(lote_id, cantidad_tomada), ...]
    """
    asignaciones = []
    faltante = cantidad_requerida
    if cantidad_requerida is None or cantidad_requerida <= 0:
        return asignaciones, 0
    for lote in lotes_ordenados:
        if faltante <= 0:
            break
        lote_id = lote[0]
        cantidad_disponible = lote[2]
        if cantidad_disponible <= 0:
            continue
        tomar = min(cantidad_disponible, faltante)
        if tomar > 0:
            asignaciones.append((lote_id, tomar))
            faltante -= tomar
    return asignaciones, faltante
