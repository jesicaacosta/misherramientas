import threading
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from tools import texto_core as core

IDIOMAS = {"Español + Inglés": "spa+eng", "Español": "spa", "Inglés": "eng"}


class ConvertidorTexto(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.path = None
        self.busy = False
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(self, text="Archivo a texto", font=ctk.CTkFont(size=28, weight="bold")
                     ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            self, text_color="gray60", anchor="w", justify="left",
            text="Extrae el texto de PDF, DOCX, HTML e imágenes (JPG, PNG, WEBP). "
                 "Todo se procesa en tu PC: el archivo no se sube a ningún lado.",
        ).grid(row=1, column=0, sticky="w", pady=(0, 16))

        # ---- Opciones ----
        card = ctk.CTkFrame(self, corner_radius=16)
        card.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        card.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(card, text="Elegir archivo…", width=150, command=self._pick
                      ).grid(row=0, column=0, padx=20, pady=(20, 10))
        self.file_label = ctk.CTkLabel(card, text="Ningún archivo seleccionado",
                                       text_color="gray60", anchor="w")
        self.file_label.grid(row=0, column=1, columnspan=3, sticky="ew", padx=10, pady=(20, 10))

        ctk.CTkLabel(card, text="Formato de salida").grid(row=1, column=0, padx=20, pady=10)
        self.fmt = ctk.CTkSegmentedButton(card, values=["TXT", "MD"])
        self.fmt.set("TXT")
        self.fmt.grid(row=1, column=1, sticky="w", padx=10, pady=10)

        ctk.CTkLabel(card, text="Idioma (OCR)").grid(row=1, column=2, padx=(20, 6), pady=10)
        self.lang = ctk.CTkOptionMenu(card, values=list(IDIOMAS), width=160)
        self.lang.grid(row=1, column=3, padx=(0, 20), pady=10)

        self.btn = ctk.CTkButton(card, text="Convertir", height=42, corner_radius=10,
                                 font=ctk.CTkFont(size=15, weight="bold"), command=self._start)
        self.btn.grid(row=2, column=0, columnspan=4, sticky="ew", padx=20, pady=(10, 8))
        self.bar = ctk.CTkProgressBar(card, mode="indeterminate")
        self.bar.grid(row=3, column=0, columnspan=4, sticky="ew", padx=20, pady=(0, 4))
        self.bar.set(0)
        self.status = ctk.CTkLabel(card, text="", anchor="w", justify="left", wraplength=640)
        self.status.grid(row=4, column=0, columnspan=4, sticky="ew", padx=20, pady=(0, 14))

        # ---- Resultado (editable) ----
        self.out = ctk.CTkTextbox(self, corner_radius=12, wrap="word")
        self.out.grid(row=3, column=0, sticky="nsew")

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="e", pady=(12, 0))
        ctk.CTkButton(actions, text="Copiar", width=110, fg_color=("gray70", "gray30"),
                      hover_color=("gray60", "gray40"), command=self._copy).pack(side="left", padx=6)
        ctk.CTkButton(actions, text="Guardar como…", width=140, command=self._save
                      ).pack(side="left")

    # ---------- acciones ----------
    def _pick(self):
        path = filedialog.askopenfilename(filetypes=[
            ("Compatibles", "*.pdf *.docx *.html *.htm *.jpg *.jpeg *.png *.webp"),
            ("Todos", "*.*"),
        ])
        if path:
            self.path = path
            self.file_label.configure(text=path, text_color=("gray10", "gray90"))

    def _start(self):
        if self.busy:
            return
        if not self.path:
            self.status.configure(text="⚠️ Elegí un archivo primero.")
            return
        self.busy = True
        self.btn.configure(state="disabled")
        self.bar.start()
        self.status.configure(text="Procesando…")
        args = (self.path, self.fmt.get().lower(), IDIOMAS[self.lang.get()])
        threading.Thread(target=self._work, args=args, daemon=True).start()

    def _work(self, path, fmt, idioma):
        try:
            texto = core.convertir(
                path, fmt, idioma,
                avisar=lambda m: self.after(0, lambda: self.status.configure(text=m)),
            )
            self.after(0, self._done, texto)
        except core.ConversionError as e:
            self.after(0, self._fail, str(e))
        except Exception as e:
            self.after(0, self._fail, f"Error inesperado: {e}")

    def _finish(self):
        self.bar.stop()
        self.bar.set(0)
        self.btn.configure(state="normal")
        self.busy = False

    def _done(self, texto):
        self._finish()
        self.out.delete("1.0", "end")
        self.out.insert("1.0", texto)
        if texto.strip():
            self.status.configure(text=f"✅ Listo: {len(texto.split())} palabras extraídas.")
        else:
            self.status.configure(text="⚠️ No se encontró texto en el archivo.")

    def _fail(self, msg):
        self._finish()
        self.status.configure(text=f"⚠️ {msg}")

    def _copy(self):
        contenido = self.out.get("1.0", "end-1c")
        if contenido.strip():
            self.clipboard_clear()
            self.clipboard_append(contenido)
            self.status.configure(text="📋 Copiado al portapapeles.")

    def _save(self):
        contenido = self.out.get("1.0", "end-1c")
        if not contenido.strip():
            return
        ext = "." + self.fmt.get().lower()
        src = Path(self.path) if self.path else None
        destino = filedialog.asksaveasfilename(
            defaultextension=ext,
            initialfile=(src.stem if src else "resultado") + ext,
            initialdir=str(src.parent) if src else None,
            filetypes=[("Markdown" if ext == ".md" else "Texto", f"*{ext}")],
        )
        if destino:
            Path(destino).write_text(contenido, encoding="utf-8")
            self.status.configure(text=f"💾 Guardado en {destino}")
