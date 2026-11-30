"""Guarda configuraciones y datos simples en tu carpeta de usuario."""
import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".mis_herramientas"
CONFIG_FILE = CONFIG_DIR / "config.json"


def _load() -> dict:
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def get(key, default=None):
    return _load().get(key, default)


def set(key, value):
    data = _load()
    data[key] = value
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def save_json(nombre: str, data):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    (CONFIG_DIR / nombre).write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_json(nombre: str, por_defecto):
    """Lee un JSON de la carpeta de datos. Si no existe lo crea con `por_defecto()`.
    Si está dañado, lo resguarda como .bak en vez de pisarlo."""
    ruta = CONFIG_DIR / nombre
    if ruta.exists():
        try:
            return json.loads(ruta.read_text(encoding="utf-8"))
        except Exception:
            ruta.replace(ruta.with_suffix(".bak"))
    data = por_defecto()
    save_json(nombre, data)
    return data
