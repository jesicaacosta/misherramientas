# 🧰 Mis Herramientas — by Klyro

**Mis Herramientas** es una suite de escritorio modular hecha en Python que reúne utilidades cotidianas de procesamiento de documentos, cálculo dimensional para estampados y gestión de prompts de IA en una sola interfaz rápida y 100 % offline.

---

## 📸 Vista previa

![Vista previa de Mis Herramientas by Klyro](assets/preview.gif)

---

## 🎯 Qué problema resuelve

En flujos diarios de diseño textil, documentación e ingeniería de prompts, las tareas simples (convertir un PDF multipágina a imágenes nítidas, extraer texto limpio de un escaneo, calcular el área máxima de estampa según el talle de una prenda o reutilizar plantillas de prompts con variables) suelen dispersarse entre sitios web llenos de publicidad, límites de tamaño y riesgos de privacidad al subir archivos sensibles.

**La solución:** Una aplicación nativa para Windows con identidad visual propia (**Klyro**) que ejecuta todo localmente en la PC del usuario, sin dependencias de servidores externos, con persistencia automática y acceso en un clic desde una barra lateral unificada.

---

## 🛠️ Stack utilizado

* **Python 3.12+:** Lenguaje base de la aplicación y la lógica de negocio.
* **CustomTkinter & Pillow:** Interfaz gráfica moderna con soporte para modo oscuro/claro, *Splash Screen* animado y gestión de imágenes.
* **PyMuPDF (`pymupdf` & `pymupdf4llm`):** Renderizado de páginas PDF a PNG en distintos DPI y extracción estructurada a Markdown.
* **PyTesseract (Tesseract OCR):** Reconocimiento óptico de caracteres para extraer texto de imágenes y PDFs escaneados.
* **Mammoth, BeautifulSoup4 & Markdownify:** Conversión limpia de documentos Word (`.docx`) y páginas HTML a texto plano o Markdown.

---

## 🚀 Cómo correrlo

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/jesicaacosta/misherramientas.git](https://github.com/jesicaacosta/misherramientas.git)
   cd misherramientas