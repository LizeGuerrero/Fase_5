# =============================================================================
#  FUNDAMENTOS DE PROGRAMACIÓN - UNAD
#  Fase 5 - Evaluación Final POA
#  Problema 2: Gestión de precios de menú de restaurante
#  Lenguaje: Python 3
# =============================================================================
#
#  TABLA DE REQUERIMIENTOS
#  ─────────────────────────────────────────────────────────────────────────────
#  Entradas:
#    - Matriz de productos [Nombre, Categoría, Precio Base]
#    - Selección del usuario por número (categoría → producto)
#    - Cantidad deseada
#
#  Proceso:
#    - calcular_precio_final()  : aplica descuento si cumple condiciones
#    - mostrar_categorias()     : menú de categorías numerado
#    - mostrar_productos_cat()  : lista productos de una categoría
#    - mostrar_descuentos()     : muestra todos los descuentos configurados
#    - mostrar_desglose()       : imprime el desglose por producto
#    - gestionar_carrito()      : acumula y resume el pedido
#
#  Salidas:
#    - Precio base
#    - Descuento aplicado (si cumple condiciones)
#    - Precio final al cliente
#    - Resumen de pedido con total
# =============================================================================

from datetime import datetime

# Base de datos del menú
# Estructura: [Nombre, Categoría, Precio]

MENU = [
    ["Arepa de maíz", "Alimentos", 2000],
    ["Bandeja paisa", "Alimentos", 15000],
    ["Agua mineral 500ml", "Bebidas", 1500],
    ["Jugo natural de mora", "Bebidas", 4000],
    ["Gaseosa 350ml", "Bebidas", 2500],
    ["Postre del día", "Postres", 6000],
    ["Helado de vainilla", "Postres", 5000],
    ["Menú ejecutivo", "Especiales", 12000],
    ["Caldo de costilla", "Especiales", 8000],
    ["Cerveza nacional", "Licores", 4500],
]

# Índices para acceder a la matriz
I_NOMBRE = 0
I_CAT = 1
I_PRECIO = 2

# Emojis para cada categoría
ICONOS_CAT = {
    "Alimentos": "🍽️",
    "Bebidas": "🥤",
    "Postres": "🍮",
    "Especiales": "⭐",
    "Licores": "🍺",
}

# Configuración de descuentos disponibles
# Solo se aplica el de mayor porcentaje, no se acumulan

DESCUENTOS = [
    {"nombre": "Promo Postres", "tipo": "categoria", "categoria": "Postres", "valor": 15, "activo": True},
    {"nombre": "Happy hour fin de semana", "tipo": "dia", "dias": ["Sábado", "Domingo"], "valor": 10, "activo": True},
    {"nombre": "Descuento por cantidad (3+)", "tipo": "cantidad", "min_qty": 3, "valor": 8, "activo": True},
    {"nombre": "Descuento categoría Licores", "tipo": "categoria", "categoria": "Licores", "valor": 12, "activo": True},
    {"nombre": "Descuento día de semana", "tipo": "dia", "dias": ["Lunes", "Martes", "Miércoles"], "valor": 5,
     "activo": True},
]


# ==============================================================================
# FUNCIONES DEL SISTEMA
# ==============================================================================

def formatear_precio(precio):
    # Formatea precios al estilo colombiano con puntos
    return f"{precio:,.0f}".replace(",", ".")


def dia_semana_actual():
    # Obtiene el día de la semana actual
    dias = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    return dias[datetime.now().weekday()]


def calcular_descuentos(producto, cantidad):
    # Revisa qué descuentos aplican y retorna el de mayor porcentaje
    precio_base = producto[I_PRECIO]
    dia_hoy = dia_semana_actual()
    aplicables = []

    for desc in DESCUENTOS:
        if not desc["activo"]:
            continue

        tipo = desc["tipo"]

        if tipo == "categoria" and desc["categoria"] == producto[I_CAT]:
            aplicables.append({
                "nombre": desc["nombre"],
                "porcentaje": desc["valor"],
                "monto": precio_base * desc["valor"] / 100
            })

        elif tipo == "dia" and dia_hoy in desc["dias"]:
            aplicables.append({
                "nombre": f"{desc['nombre']} ({dia_hoy})",
                "porcentaje": desc["valor"],
                "monto": precio_base * desc["valor"] / 100
            })

        elif tipo == "cantidad" and cantidad >= desc["min_qty"]:
            aplicables.append({
                "nombre": f"{desc['nombre']} (x{cantidad})",
                "porcentaje": desc["valor"],
                "monto": precio_base * desc["valor"] / 100
            })

    # Retorna el de mayor porcentaje
    if aplicables:
        mejor_descuento = max(aplicables, key=lambda d: d["porcentaje"])
        return mejor_descuento

    return None


def calcular_precio_final(producto, cantidad=1):
    # Calcula el precio final aplicando el mejor descuento disponible
    precio_base = producto[I_PRECIO]
    descuento = calcular_descuentos(producto, cantidad)

    if descuento:
        precio_final = precio_base - descuento["monto"]
    else:
        precio_final = precio_base

    return {
        "nombre": producto[I_NOMBRE],
        "categoria": producto[I_CAT],
        "precio_base": precio_base,
        "descuento": descuento,
        "precio_final": max(precio_final, 0),
    }


# ==============================================================================
# FUNCIONES DE INTERFAZ
# ==============================================================================

def obtener_categorias():
    # Saca las categorías sin repetir
    vistas = []
    for p in MENU:
        if p[I_CAT] not in vistas:
            vistas.append(p[I_CAT])
    return vistas


def productos_por_categoria(categoria):
    # Filtra productos por categoría
    return [p for p in MENU if p[I_CAT] == categoria]


def mostrar_descuentos_disponibles():
    # Muestra todos los descuentos configurados
    ancho = 60
    print("\n" + "═" * ancho)
    print(f"  {'DESCUENTOS DISPONIBLES':^{ancho - 4}}")
    print("═" * ancho)
    print(f"  {'Descripción':<40} {'Descuento':>10}")
    print("  " + "─" * (ancho - 2))

    for i, desc in enumerate(DESCUENTOS, 1):
        estado = "✓" if desc["activo"] else "✗"
        tipo = desc["tipo"]

        # Armar la descripción según el tipo
        if tipo == "categoria":
            detalle = f"En {desc['categoria']}"
        elif tipo == "dia":
            dias_str = ", ".join(desc["dias"])
            detalle = f"Los {dias_str}"
        elif tipo == "cantidad":
            detalle = f"Comprando {desc['min_qty']}+ unidades"
        else:
            detalle = desc["nombre"]

        print(f"  [{estado}] {detalle:<36} {desc['valor']:>6}%")

    print("  " + "─" * (ancho - 2))
    print(f"  Nota: Solo se aplica el descuento de mayor porcentaje")
    print("  " + "─" * (ancho - 2))
    print(f"  Hoy es {dia_semana_actual()}")
    print("═" * ancho)


def mostrar_categorias():
    # Menú principal de categorías
    cats = obtener_categorias()
    ancho = 52
    print("\n" + "═" * ancho)
    print(f"  {'CATEGORÍAS DEL MENÚ':^{ancho - 4}}")
    print(f"  {dia_semana_actual()}, {datetime.now().strftime('%d/%m/%Y')}")
    print("═" * ancho)
    for i, cat in enumerate(cats, 1):
        icono = ICONOS_CAT.get(cat, "  ")
        prods = productos_por_categoria(cat)
        print(f"  [{i}]  {icono}  {cat:<18}  ({len(prods)} productos)")
    print("─" * ancho)
    print(f"  [9]  Ver descuentos disponibles")
    print(f"  [0]  Finalizar y ver resumen del pedido")
    print("═" * ancho)
    return cats


def mostrar_productos_categoria(categoria):
    # Lista los productos de una categoría
    prods = productos_por_categoria(categoria)
    icono = ICONOS_CAT.get(categoria, "")
    ancho = 50

    print(f"\n  {icono}  {categoria.upper()}")
    print("  " + "─" * (ancho - 2))
    print(f"  {'#':<4} {'Producto':<26} {'Precio':>12}")
    print("  " + "─" * (ancho - 2))

    for i, p in enumerate(prods, 1):
        r = calcular_precio_final(p, 1)
        desc_badge = "  ★" if r["descuento"] else ""
        print(f"  [{i}] {p[I_NOMBRE]:<26} ${formatear_precio(r['precio_base']):>10}{desc_badge}")

    print("  " + "─" * (ancho - 2))
    print(f"  [0] ← Volver a categorías")
    print("  " + "─" * (ancho - 2))
    if any(calcular_precio_final(p, 1)["descuento"] for p in prods):
        print(f"  ★ = tiene descuento activo hoy")
    return prods


def mostrar_desglose(resultado, cantidad):
    # Muestra el detalle del precio con descuento aplicado
    r = resultado

    precio_unitario = r['precio_base']
    subtotal = precio_unitario * cantidad

    if r['descuento']:
        d = r['descuento']

        descuento_unitario = d['monto']
        descuento_total = descuento_unitario * cantidad

        precio_final_unitario = r['precio_final']
        total_final = precio_final_unitario * cantidad
    else:
        descuento_unitario = 0
        descuento_total = 0
        precio_final_unitario = precio_unitario
        total_final = subtotal

    sep = "─" * 58

    print(f"\n  ┌{sep}┐")
    print(f"  │  {r['nombre']:<43} │")
    print(f"  │  Categoría: {r['categoria']:<18} Cantidad: {cantidad:<7} │")
    print(f"  ├{sep}┤")

    # Precio unitario
    print(f"  │  {'Precio unitario:':<35} ${formatear_precio(precio_unitario):>12} │")

    # Subtotal antes del descuento
    print(f"  │  {'Subtotal original:':<35} ${formatear_precio(subtotal):>12} │")

    # Descuento
    if r['descuento']:
        print(f"  ├{sep}┤")
        print(f"  │  {'Descuento aplicado:':<56}│")
        print(f"  │  ▸ {d['nombre']:<52}│")
        print(
            f"  │    {d['porcentaje']}% por unidad "
            f"(-${formatear_precio(descuento_unitario)}){'':<16}│"
        )
        print(
            f"  │    Ahorro total:{'':<20} "
            f"-${formatear_precio(descuento_total):>10} │"
        )
    else:
        print(f"  │  {'Descuento:':<35} {'Ninguno':>12} │")

    print(f"  ├{sep}┤")

    # Precio final unitario
    print(
        f"  │  {'Precio final por unidad:':<35} "
        f"${formatear_precio(precio_final_unitario):>12} │"
    )

    # Total final
    print(
        f"  │  {'TOTAL A PAGAR:':<35} "
        f"${formatear_precio(total_final):>12} │"
    )

    print(f"  └{sep}┘")


def pedir_numero(mensaje, minimo, maximo):
    # Lee un número del usuario con validación
    while True:
        print(f"\n  {mensaje}: ", end="")
        entrada = input().strip()
        if entrada.isdigit():
            n = int(entrada)
            if minimo <= n <= maximo:
                return n
        print(f"  ✗  Ingresa un número entre {minimo} y {maximo}.")


# ==============================================================================
# PROGRAMA PRINCIPAL
# ==============================================================================

def gestionar_carrito():
    carrito = []

    print("\n╔══════════════════════════════════════════════════╗")
    print("║   SISTEMA DE GESTIÓN DE PRECIOS — RESTAURANTE   ║")
    print("╚══════════════════════════════════════════════════╝")

    while True:
        # Mostrar menú de categorías
        cats = mostrar_categorias()
        op_cat = pedir_numero("Elige una opción", 0, 9)

        if op_cat == 0:
            break

        if op_cat == 9:
            mostrar_descuentos_disponibles()
            input("\n  Presiona Enter para continuar...")
            continue

        categoria = cats[op_cat - 1]

        # Mostrar productos de la categoría seleccionada
        prods = mostrar_productos_categoria(categoria)
        op_prod = pedir_numero("Elige un producto (0 para volver)", 0, len(prods))

        if op_prod == 0:
            continue

        producto = prods[op_prod - 1]

        # Pedir cantidad
        print(f"\n  Cantidad de '{producto[I_NOMBRE]}': ", end="")
        try:
            cantidad = int(input().strip())
            if cantidad < 1:
                raise ValueError
        except ValueError:
            print("  ✗  Cantidad inválida, se omite.")
            continue

        # Calcular y mostrar desglose
        resultado = calcular_precio_final(producto, cantidad)
        mostrar_desglose(resultado, cantidad)

        carrito.append((resultado, cantidad))

        items_total = sum(c for _, c in carrito)
        total_acum = sum(r["precio_final"] * q for r, q in carrito)
        print(f"\n  Carrito: {len(carrito)} ítem(s), {items_total} unidad(es)  |  "
              f"Acumulado: ${formatear_precio(total_acum)}")

        print("\n  ¿Agregar otro producto? (S/N): ", end="")
        if input().strip().upper() != "S":
            break

    # Resumen final del pedido - DETALLADO
    if not carrito:
        print("\n  Carrito vacío. ¡Hasta pronto!\n")
        return

    print("\n\n" + "═" * 70)
    print("  RESUMEN DETALLADO DE PEDIDO")
    print("═" * 70)

    total_sin_desc = 0
    total_descuentos = 0

    for idx, (r, qty) in enumerate(carrito, 1):
        precio_unitario = r["precio_base"]
        subtotal_original = precio_unitario * qty

        print(f"\n  [{idx}] {r['nombre']} x {qty}")
        print(f"      Precio unitario: ${formatear_precio(precio_unitario)}")
        print(f"      Subtotal: ${formatear_precio(subtotal_original)}")

        if r["descuento"]:
            d = r["descuento"]
            descuento_total = d["monto"] * qty
            subtotal_con_desc = subtotal_original - descuento_total

            print(f"      Descuento: {d['nombre']} ({d['porcentaje']}%)")
            print(f"      Ahorro: -${formatear_precio(descuento_total)}")
            print(f"      Total con descuento: ${formatear_precio(subtotal_con_desc)}")

            total_descuentos += descuento_total
        else:
            print(f"      Sin descuento aplicable")
            subtotal_con_desc = subtotal_original

        total_sin_desc += subtotal_original

    total_final = total_sin_desc - total_descuentos

    print("\n" + "  " + "─" * 68)
    print(f"  {'SUBTOTAL (sin descuentos):':<45} ${formatear_precio(total_sin_desc):>18}")

    if total_descuentos > 0:
        print(f"  {'DESCUENTOS TOTALES:':<45} -${formatear_precio(total_descuentos):>17}")

    print("  " + "═" * 68)
    print(f"  {'TOTAL A PAGAR:':<45} ${formatear_precio(total_final):>18}")
    print("  " + "═" * 68)

    if total_descuentos > 0:
        porcentaje_ahorro = (total_descuentos / total_sin_desc) * 100
        print(f"\n  ¡Ahorraste ${formatear_precio(total_descuentos)} ({porcentaje_ahorro:.1f}%) en esta compra!")

    print(f"\n  ¡Gracias por su pedido!\n")


if __name__ == "__main__":
    gestionar_carrito()