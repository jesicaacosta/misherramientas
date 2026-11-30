import os
import threading
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
import fitz  # PyMuPDF


class PdfAPng(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.pdf_path = None
        self.out_dir = None
        self.last_out = None
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="PDF a PNG", font=ctk.CTkFont(size=28, weight="bold")
                     ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(self, text="Convierte cada página de un PDF en una imagen PNG.",
                     text_color="gray60").grid(row=1, column=0, sticky="w", pady=(0, 20))

        card = ctk.CTkFrame(self, corner_radius=16)
        card.grid(row=2, column=0, sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        # PDF
        ctk.CTkButton(card, text="Elegir PDF…", width=150, command=self._pick_pdf
                      ).grid(row=0, column=0, padx=20, pady=(20, 10))
        self.pdf_label = ctk.CTkLabel(card, text="Ningún archivo seleccionado",
                                      text_color="gray60", anchor="w")
        self.pdf_label.grid(row=0, column=1, sticky="ew", padx=10, pady=(20, 10))

        # Carpeta destino
        ctk.CTkButton(card, text="Carpeta destino…", width=150, fg_color=("gray70", "gray30"),
                      hover_color=("gray60", "gray40"), command=self._pick_out
                      ).grid(row=1, column=0, padx=20, pady=10)
        self.out_label = ctk.CTkLabel(card, text="Se crea una carpeta junto al PDF",
                                      text_color="gray60", anchor="w")
        self.out_label.grid(row=1, column=1, sticky="ew", padx=10, pady=10)

        # Calidad
        ctk.CTkLabel(card, text="Calidad (DPI)").grid(row=2, column=0, padx=20, pady=10)
        self.dpi = ctk.CTkSegmentedButton(card, values=["72", "150", "200", "300"])
        self.dpi.set("150")
        self.dpi.grid(row=2, column=1, sticky="w", padx=10, pady=10)

        # Acción
        self.btn = ctk.CTkButton(card, text="Convertir", height=42, corner_radius=10,
                                 font=ctk.CTkFont(size=15, weight="bold"), command=self._start)
        self.btn.grid(row=3, column=0, columnspan=2, sticky="ew", padx=20, pady=(15, 10))

        self.progress = ctk.CTkProgressBar(card)
        self.progress.set(0)
        self.progress.grid(row=4, column=0, columnspan=2, sticky="ew", padx=20, pady=(5, 5))

        self.status = ctk.CTkLabel(card, text="", anchor="w")
        self.status.grid(row=5, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 10))

        self.open_btn = ctk.CTkButton(card, text="Abrir carpeta", width=150,
                                      command=lambda: os.startfile(self.last_out))
        # (se muestra solo cuando termina)

    def _pick_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if path:
            self.pdf_path = path
            self.pdf_label.configure(text=path, text_color=("gray10", "gray90"))

    def _pick_out(self):
        path = filedialog.askdirectory()
        if path:
            self.out_dir = path
            self.out_label.configure(text=path, text_color=("gray10", "gray90"))

    def _start(self):
        if not self.pdf_path:
            self.status.configure(text="⚠️ Elegí un PDF primero.")
            return
        self.btn.configure(state="disabled")
        self.open_btn.grid_forget()
        self.progress.set(0)
        self.status.configure(text="Convirtiendo…")
        threading.Thread(target=self._convert, daemon=True).start()

    def _convert(self):
        try:
            base = Path(self.pdf_path)
            out = Path(self.out_dir) if self.out_dir else base.parent / base.stem
            out.mkdir(parents=True, exist_ok=True)
            zoom = int(self.dpi.get()) / 72
            mat = fitz.Matrix(zoom, zoom)

            doc = fitz.open(self.pdf_path)
            total = len(doc)
            for i, page in enumerate(doc, start=1):
                page.get_pixmap(matrix=mat, alpha=False).save(out / f"{base.stem}_{i:03d}.png")
                self.after(0, self._update, i, total)
            doc.close()
            self.after(0, self._done, out, total)
        except Exception as e:
            self.after(0, self._error, str(e))

    def _update(self, i, total):
        self.progress.set(i / total)
        self.status.configure(text=f"Página {i} de {total}…")

    def _done(self, out, total):
        self.last_out = str(out)
        self.status.configure(text=f"✅ Listo: {total} página(s) guardadas en {out}")
        self.open_btn.grid(row=6, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 20))
        self.btn.configure(state="normal")

    def _error(self, msg):
        self.status.configure(text=f"⚠️ Error: {msg}")
        self.btn.configure(state="normal")
