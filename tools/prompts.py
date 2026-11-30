import uuid
import webbrowser
from tkinter import messagebox

import customtkinter as ctk

import config
from tools.prompts_core import render, variables

ARCHIVO = "prompts.json"
GRIS = ("gray70", "gray30")
GRIS_HOVER = ("gray60", "gray40")
AZUL = ("#3B8ED0", "#1F6AA5")

EJEMPLO = {
    "nombre": "Remera: diseño limpio + agregar detalle",
    "texto": (
        "Te paso la imagen de una remera. Quiero que me entregues únicamente el diseño "
        "estampado, aislado de la prenda.\n\n"
        "Requisitos:\n"
        "- Fondo transparente (PNG), sin remera, sin sombras, pliegues ni texturas de tela.\n"
        "- Máxima calidad y resolución, con bordes limpios y nítidos, sin pixelado, halos "
        "ni imperfecciones.\n"
        "- Respetá el diseño original al máximo: mismos colores, trazos, proporciones y "
        "composición. No cambies nada que no te pida.\n\n"
        "Única modificación: agregar {{qué agregar|ej: los ojos de la Virgen}}.\n"
        "Debe tener el mismo estilo del resto del dibujo (técnica, nivel de detalle, paleta "
        "y grosor de línea), integrado de forma natural y sin imperfecciones.\n\n"
        "Referencia para que sepas de qué se trata el diseño: "
        "{{de qué se trata|ej: la Virgen de Luján}}."
    ),
}


class BibliotecaPrompts(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.current_id = None
        self.var_entries = {}
        self.prompts = config.load_json(ARCHIVO, lambda: [dict(EJEMPLO, id=uuid.uuid4().hex)])
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(self, text="Biblioteca de prompts", font=ctk.CTkFont(size=28, weight="bold")
                     ).grid(row=0, column=0, columnspan=2, sticky="w")
        ctk.CTkLabel(self, text_color="gray60", anchor="w",
                     text="Guardá tus prompts una vez; completá los datos que cambian y copialo."
                     ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 16))

        # ---------- Izquierda: lista ----------
        left = ctk.CTkFrame(self, width=270, corner_radius=16)
        left.grid(row=2, column=0, sticky="ns", padx=(0, 16))
        left.grid_propagate(False)
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(2, weight=1)
        ctk.CTkButton(left, text="＋  Nuevo prompt", height=36, command=self._new
                      ).grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
        self.search = ctk.CTkEntry(left, placeholder_text="Buscar…")
        self.search.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))
        self.search.bind("<KeyRelease>", lambda e: self._refresh_list())
        self.list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.list.grid(row=2, column=0, sticky="nsew", padx=4, pady=(0, 8))

        # ---------- Derecha: dos pantallas superpuestas ----------
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=2, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)
        self.ver = self._build_ver(right)
        self.editar = self._build_editar(right)
        for f in (self.ver, self.editar):
            f.grid(row=0, column=0, sticky="nsew")

        self._refresh_list()
        self._select(self.prompts[0]["id"] if self.prompts else None)

    # ======================= Pantalla 1: USAR / COPIAR =======================
    def _build_ver(self, parent):
        f = ctk.CTkFrame(parent, corner_radius=16)
        f.grid_columnconfigure(0, weight=1)
        f.grid_rowconfigure(5, weight=1)

        top = ctk.CTkFrame(f, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 0))
        top.grid_columnconfigure(0, weight=1)
        self.title_lbl = ctk.CTkLabel(top, text="", font=ctk.CTkFont(size=20, weight="bold"),
                                      anchor="w", justify="left", wraplength=460)
        self.title_lbl.grid(row=0, column=0, sticky="w")
        self.btn_edit = ctk.CTkButton(top, text="✏️  Editar prompt", width=150, fg_color=GRIS,
                                      hover_color=GRIS_HOVER, command=self._go_edit)
        self.btn_edit.grid(row=0, column=1, padx=(10, 0))

        self.vars_title = ctk.CTkLabel(f, text="1 · Completá los datos", anchor="w",
                                       font=ctk.CTkFont(size=14, weight="bold"))
        self.vars_title.grid(row=1, column=0, sticky="w", padx=20, pady=(16, 0))
        self.vars_help = ctk.CTkLabel(
            f, anchor="w", justify="left", wraplength=600, text_color="gray60",
            text="Este prompt tiene huecos. Lo que escribas en cada campo se inserta "
                 "en su lugar y lo ves abajo, ya armado.")
        self.vars_help.grid(row=2, column=0, sticky="w", padx=20)
        self.vars_frame = ctk.CTkFrame(f, fg_color="transparent")
        self.vars_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(6, 0))
        self.vars_frame.grid_columnconfigure(0, minsize=190)
        self.vars_frame.grid_columnconfigure(1, weight=1)
        self.vars_widgets = [self.vars_title, self.vars_help, self.vars_frame]

        self.out_title = ctk.CTkLabel(f, text="", anchor="w", font=ctk.CTkFont(size=14, weight="bold"))
        self.out_title.grid(row=4, column=0, sticky="w", padx=20, pady=(14, 4))
        # Solo lectura: acá no se edita nada, solo se copia
        self.preview = ctk.CTkTextbox(f, wrap="word", corner_radius=10, fg_color=("gray90", "gray17"))
        self.preview.grid(row=5, column=0, sticky="nsew", padx=20)
        self.preview.configure(state="disabled")

        botones = ctk.CTkFrame(f, fg_color="transparent")
        botones.grid(row=6, column=0, sticky="w", padx=20, pady=(12, 0))
        ctk.CTkButton(botones, text="📋  Copiar", width=140, height=40,
                      font=ctk.CTkFont(size=14, weight="bold"), command=self._copy
                      ).pack(side="left", padx=(0, 8))
        for nombre, url in (("Copiar y abrir ChatGPT", "https://chatgpt.com"),
                            ("Copiar y abrir Claude", "https://claude.ai/new")):
            ctk.CTkButton(botones, text=nombre, height=40, fg_color=GRIS, hover_color=GRIS_HOVER,
                          command=lambda u=url: self._copy(u)).pack(side="left", padx=4)
        self.status = ctk.CTkLabel(f, text="", anchor="w", justify="left", wraplength=620)
        self.status.grid(row=7, column=0, sticky="ew", padx=20, pady=(8, 16))
        return f

    # ======================= Pantalla 2: EDITAR =======================
    def _build_editar(self, parent):
        f = ctk.CTkFrame(parent, corner_radius=16, border_width=2, border_color=AZUL)
        f.grid_columnconfigure(0, weight=1)
        f.grid_rowconfigure(3, weight=1)
        ctk.CTkLabel(f, text="✏️  Editando prompt", font=ctk.CTkFont(size=20, weight="bold"),
                     anchor="w").grid(row=0, column=0, sticky="w", padx=20, pady=(18, 8))
        self.name_entry = ctk.CTkEntry(f, placeholder_text="Nombre del prompt")
        self.name_entry.grid(row=1, column=0, sticky="ew", padx=20)
        ctk.CTkLabel(
            f, anchor="w", justify="left", text_color="gray60", wraplength=620,
            text="Para dejar un hueco que completás cada vez, escribí {{nombre}}.\n"
                 "Opcional: {{nombre|ejemplo}} muestra el ejemplo como ayuda en el campo.\n"
                 "Ej.:  Agregá {{qué agregar|ej: los ojos}} al dibujo."
        ).grid(row=2, column=0, sticky="w", padx=20, pady=(10, 6))
        self.tpl = ctk.CTkTextbox(f, wrap="word", corner_radius=10)
        self.tpl.grid(row=3, column=0, sticky="nsew", padx=20)
        acciones = ctk.CTkFrame(f, fg_color="transparent")
        acciones.grid(row=4, column=0, sticky="w", padx=20, pady=(12, 16))
        ctk.CTkButton(acciones, text="💾  Guardar", width=120, height=36, command=self._save_edit
                      ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(acciones, text="Cancelar", width=100, height=36, fg_color=GRIS,
                      hover_color=GRIS_HOVER, command=self._cancel).pack(side="left", padx=4)
        ctk.CTkButton(acciones, text="Duplicar", width=100, height=36, fg_color=GRIS,
                      hover_color=GRIS_HOVER, command=self._duplicate).pack(side="left", padx=4)
        ctk.CTkButton(acciones, text="Eliminar", width=100, height=36, fg_color="#B3402F",
                      hover_color="#8F3224", command=self._delete).pack(side="left", padx=4)
        return f

    # ======================= Lógica =======================
    def _current(self):
        return next((p for p in self.prompts if p["id"] == self.current_id), None)

    def _show(self, pantalla):
        pantalla.tkraise()

    @staticmethod
    def _set_text(box, texto):
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", texto)
        box.configure(state="disabled")

    def _refresh_list(self):
        q = self.search.get().strip().lower()
        for w in self.list.winfo_children():
            w.destroy()
        for p in self.prompts:
            if q and q not in p["nombre"].lower() and q not in p["texto"].lower():
                continue
            activo = p["id"] == self.current_id
            ctk.CTkButton(
                self.list, text=p["nombre"], anchor="w", height=36, corner_radius=8,
                fg_color=("gray85", "gray20") if activo else "transparent",
                text_color=("gray10", "gray90"), hover_color=("gray80", "gray25"),
                command=lambda i=p["id"]: self._select(i),
            ).pack(fill="x", pady=2, padx=4)

    def _select(self, pid):
        self.current_id = pid
        p = self._current()
        self.var_entries = {}  # al cambiar de prompt, los campos arrancan vacíos
        self.title_lbl.configure(
            text=p["nombre"] if p else "No hay prompts todavía. Creá uno con «＋ Nuevo prompt».")
        self.btn_edit.configure(state="normal" if p else "disabled")
        self.status.configure(text="")
        self._build_vars()
        self._refresh_list()
        self._show(self.ver)

    def _build_vars(self):
        previos = {k: e.get() for k, e in self.var_entries.items()}
        for w in self.vars_frame.winfo_children():
            w.destroy()
        self.var_entries = {}
        p = self._current()
        campos = variables(p["texto"]) if p else {}
        if campos:
            for w in self.vars_widgets:
                w.grid()
            self.out_title.configure(text="2 · Prompt listo para copiar")
            for i, (nombre, ejemplo) in enumerate(campos.items()):
                ctk.CTkLabel(self.vars_frame, text=nombre[:1].upper() + nombre[1:], anchor="w",
                             justify="left", wraplength=180).grid(
                    row=i, column=0, sticky="w", padx=(0, 14), pady=5)
                e = ctk.CTkEntry(self.vars_frame, placeholder_text=ejemplo or "Escribí acá…")
                e.grid(row=i, column=1, sticky="ew", pady=5)
                if previos.get(nombre):
                    e.insert(0, previos[nombre])
                e.bind("<KeyRelease>", self._update_preview)
                self.var_entries[nombre] = e
        else:
            for w in self.vars_widgets:
                w.grid_remove()
            self.out_title.configure(text="Prompt listo para copiar" if p else "")
        self._update_preview()

    def _valores(self):
        return {k: e.get().strip() for k, e in self.var_entries.items()}

    def _update_preview(self, event=None):
        p = self._current()
        self._set_text(self.preview, render(p["texto"], self._valores()) if p else "")

    def _copy(self, url=None):
        p = self._current()
        texto = self.preview.get("1.0", "end-1c")
        if not p or not texto.strip():
            return
        self.clipboard_clear()
        self.clipboard_append(texto)
        valores = self._valores()
        faltan = [n for n in variables(p["texto"]) if not valores.get(n)]
        msg = "📋 Copiado al portapapeles."
        if faltan:
            msg = "⚠️ Copiado, pero te falta completar: " + ", ".join(faltan) + "."
        if url:
            webbrowser.open(url)
            msg += " Se abrió el navegador: pegalo con Ctrl+V."
        self.status.configure(text=msg)

    # ---------- Editar ----------
    def _go_edit(self):
        p = self._current()
        if not p:
            return
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, p["nombre"])
        self.tpl.delete("1.0", "end")
        self.tpl.insert("1.0", p["texto"])
        self._show(self.editar)

    def _save_edit(self):
        p = self._current()
        if not p:
            return
        p["nombre"] = self.name_entry.get().strip() or "Sin título"
        p["texto"] = self.tpl.get("1.0", "end-1c")
        config.save_json(ARCHIVO, self.prompts)
        self.title_lbl.configure(text=p["nombre"])
        self._build_vars()
        self._refresh_list()
        self._show(self.ver)
        self.status.configure(text="💾 Guardado.")

    def _cancel(self):
        p = self._current()
        if p and not p["texto"].strip():  # prompt nuevo que no llegó a escribirse
            self.prompts.remove(p)
            config.save_json(ARCHIVO, self.prompts)
            self._select(self.prompts[0]["id"] if self.prompts else None)
        else:
            self._show(self.ver)

    def _new(self):
        p = {"id": uuid.uuid4().hex, "nombre": "Nuevo prompt", "texto": ""}
        self.prompts.insert(0, p)
        config.save_json(ARCHIVO, self.prompts)
        self._select(p["id"])
        self._go_edit()
        self.name_entry.focus()
        self.name_entry.select_range(0, "end")

    def _duplicate(self):
        p = self._current()
        if not p:
            return
        copia = {"id": uuid.uuid4().hex, "nombre": p["nombre"] + " (copia)", "texto": p["texto"]}
        self.prompts.insert(0, copia)
        config.save_json(ARCHIVO, self.prompts)
        self._select(copia["id"])
        self._go_edit()

    def _delete(self):
        p = self._current()
        if not p or not messagebox.askyesno("Eliminar", f"¿Eliminar «{p['nombre']}»?"):
            return
        self.prompts.remove(p)
        config.save_json(ARCHIVO, self.prompts)
        self._select(self.prompts[0]["id"] if self.prompts else None)
