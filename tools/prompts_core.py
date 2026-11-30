"""Variables de los prompts. Sintaxis:  {{nombre}}  o  {{nombre|ejemplo de ayuda}}"""
import re

VAR_RE = re.compile(r"\{\{\s*([^{}|]+?)\s*(?:\|\s*([^{}]*?)\s*)?\}\}")


def variables(plantilla: str) -> dict:
    """{nombre: ejemplo} en orden de aparición, sin repetidos."""
    out = {}
    for nombre, ejemplo in VAR_RE.findall(plantilla):
        nombre = nombre.strip()
        if nombre not in out or (ejemplo and not out[nombre]):
            out[nombre] = ejemplo
    return out


def render(plantilla: str, valores: dict) -> str:
    """Reemplaza cada hueco por su valor; si está vacío deja {{nombre}} visible."""
    def reemplazo(m):
        nombre = m.group(1).strip()
        return valores.get(nombre) or "{{" + nombre + "}}"
    return VAR_RE.sub(reemplazo, plantilla)
