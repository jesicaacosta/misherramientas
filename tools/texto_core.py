"""Conversión de archivos a texto / Markdown.

Sin interfaz: se puede reutilizar desde cualquier otra herramienta.
Todo se procesa localmente, nada se envía a internet.
"""
import re
import shutil
from pathlib import Path

TESSERACT_WIN = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
IMAGENES = {".jpg", ".jpeg", ".png", ".webp"}
SOPORTADAS = {".pdf", ".docx", ".html", ".htm"} | IMAGENES


class ConversionError(Exception):
    """Error 'esperable', con un mensaje pensado para mostrarle al usuario."""


def _limpiar(texto: str) -> str:
    texto = re.sub(r"[ \t]+\n", "\n", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto).strip()
    return texto + "\n" if texto else ""


# ---------------------------------------------------------------- OCR
def _tesseract():
    try:
        import pytesseract
    except ImportError as e:
        raise ConversionError("Falta la librería pytesseract: pip install pytesseract") from e
    if not shutil.which("tesseract"):
        if Path(TESSERACT_WIN).exists():
            pytesseract.pytesseract.tesseract_cmd = TESSERACT_WIN
        else:
            raise ConversionError(
                "Para leer imágenes o PDFs escaneados necesito Tesseract OCR, "
                "y no lo encuentro en esta PC.\nInstalalo (con el idioma Español) "
                "y volvé a intentar."
            )
    return pytesseract


def _ocr(img, idioma: str) -> str:
    pt = _tesseract()
    try:
        return pt.image_to_string(img, lang=idioma).strip()
    except Exception as e:
        raise ConversionError(
            f"Falló el OCR: {e}\n¿Está instalado el idioma '{idioma}' en Tesseract?"
        ) from e


# ---------------------------------------------------------- por formato
def _imagen(path: Path, idioma: str) -> str:
    from PIL import Image, ImageOps

    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")  # respeta la rotación de fotos
    return _ocr(im, idioma)


def _pdf(path: Path, fmt: str, idioma: str, avisar) -> str:
    import fitz  # PyMuPDF
    from PIL import Image

    with fitz.open(path) as doc:
        if doc.needs_pass:
            raise ConversionError("El PDF está protegido con contraseña.")
        crudo = "\n\n".join(p.get_text().strip() for p in doc)
        total = len(doc)

        if len(crudo.strip()) < 20:  # sin capa de texto -> PDF escaneado
            partes = []
            for i, page in enumerate(doc, start=1):
                avisar(f"OCR: página {i} de {total}…")
                pix = page.get_pixmap(matrix=fitz.Matrix(300 / 72, 300 / 72), alpha=False)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                partes.append(_ocr(img, idioma))
            return "\n\n".join(partes)

    if fmt == "txt":
        return crudo
    import pymupdf4llm

    return pymupdf4llm.to_markdown(str(path))


def _docx(path: Path, fmt: str) -> str:
    import mammoth

    with open(path, "rb") as f:
        if fmt == "txt":
            return mammoth.extract_raw_text(f).value
        html = mammoth.convert_to_html(f).value
    from markdownify import markdownify

    return markdownify(html, heading_style="ATX", strip=["img"])


def _html(path: Path, fmt: str) -> str:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(path.read_bytes(), "html.parser")  # detecta la codificación sola
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    if fmt == "md":
        from markdownify import markdownify

        return markdownify(str(soup), heading_style="ATX", strip=["img"])
    return "\n".join(line.strip() for line in soup.get_text("\n").splitlines())


# ------------------------------------------------------------- público
def convertir(ruta, formato: str = "txt", idioma: str = "spa+eng", avisar=lambda msg: None) -> str:
    """Devuelve el texto (formato 'txt') o Markdown (formato 'md') del archivo."""
    path = Path(ruta)
    ext = path.suffix.lower()
    if ext not in SOPORTADAS:
        raise ConversionError(f"Formato no soportado: {ext or 'sin extensión'}")

    if ext == ".pdf":
        texto = _pdf(path, formato, idioma, avisar)
    elif ext == ".docx":
        texto = _docx(path, formato)
    elif ext in (".html", ".htm"):
        texto = _html(path, formato)
    else:
        avisar("Leyendo imagen con OCR…")
        texto = _imagen(path, idioma)
    return _limpiar(texto)
