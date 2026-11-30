"""Cálculo de medidas de estampa. Sin interfaz."""


def num(texto) -> float:
    """Acepta coma o punto decimal."""
    t = str(texto).strip().replace(",", ".")
    try:
        v = float(t)
    except ValueError:
        raise ValueError(f"«{texto}» no es un número válido") from None
    if v <= 0:
        raise ValueError("los números deben ser mayores que 0")
    return v


def fmt(v: float, dec: int = 1) -> str:
    """27.5 -> '27,5' ; 28.0 -> '28'"""
    s = f"{v:.{dec}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",")


def caja_maxima(prenda: dict, talle: dict):
    """(ancho_cm, alto_cm) máximos de estampa para ese talle."""
    return (talle["ancho"] * prenda["pct_ancho"] / 100,
            talle["largo"] * prenda["pct_alto"] / 100)


def ajustar(caja_w: float, caja_h: float, px_w: int, px_h: int):
    """Tamaño (cm) del diseño al ajustarlo dentro de la caja sin deformarlo."""
    ratio = px_w / px_h
    if ratio >= caja_w / caja_h:
        w = caja_w
        h = w / ratio
    else:
        h = caja_h
        w = h * ratio
    return w, h


def dpi(px_w: int, ancho_cm: float) -> float:
    return px_w / (ancho_cm / 2.54)


def icono_calidad(d: float) -> str:
    return "✅" if d >= 300 else "⚠️" if d >= 150 else "❌"


def tabla_texto(prenda: dict, diseno: dict | None = None) -> str:
    """Texto listo para pegar en un mensaje a la imprenta."""
    lineas = [
        prenda["nombre"],
        f"Estampa máxima: {fmt(prenda['pct_ancho'])}% del ancho × {fmt(prenda['pct_alto'])}% del largo",
        "",
    ]
    for t in prenda["talles"]:
        cw, ch = caja_maxima(prenda, t)
        linea = f"{t['talle']}: máx. {fmt(cw)} × {fmt(ch)} cm"
        if diseno:
            w, h = ajustar(cw, ch, diseno["w"], diseno["h"])
            linea += f"  →  diseño {fmt(w)} × {fmt(h)} cm ({round(dpi(diseno['w'], w))} DPI)"
        lineas.append(linea)
    return "\n".join(lineas)
