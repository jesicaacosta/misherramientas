import uuid
from tkinter import messagebox

import customtkinter as ctk

import config

ARCHIVO = "checklist.json"
GRIS = ("gray70", "gray30")
GRIS_HOVER = ("gray60", "gray40")

SEMILLA = [
    ("Objetivo claro",
     "Qué quiero obtener exactamente. Una tarea principal por prompt."),
    ("Contexto",
     "Para qué lo voy a usar y quién lo va a ver o leer."),
    ("Material de referencia",
     "Adjuntar imágenes o archivos y aclarar qué es cada uno."),
    ("Qué NO debe cambiar",
     "Limitar el alcance: «respetá todo lo demás, no modifiques nada más»."),
    ("Formato de salida",
     "Tipo de archivo, tamaño, fondo, idioma, extensión o estructura del resultado."),
    ("Estilo y nivel de detalle",
     "Ser concreto: técnica, paleta, tono. «Detallado» solo es ambiguo."),
    ("Restricciones explícitas",
     "Decir lo que se debe evitar, no solo lo que se quiere."),
    ("Un ejemplo del resultado esperado",
     "Si existe, mostrar uno o describir cómo se vería bien."),
    ("Ser específico, no vago",
     "Usar nombres, números, medidas y términos exactos."),
    ("Dividir si es complejo",
     "Pasos chicos y encadenados suelen salir mejor que un pedido enorme."),
    ("Pedir que pregunte si falta algo",
     "En tareas largas: «si necesitás más información, preguntame antes»."),
    ("Iterar con correcciones puntuales",
     "Si falla, indicar qué ajustar en el resultado en vez de reescribir todo."),
    ("Guardarlo si funcionó",
     "Pasarlo a la Biblioteca de prompts con {{variables}} para reutilizarlo."),
]


def _semilla():
    return [{"id": uuid.uuid4().hex, "texto": t, "detalle": d} for t, d in SEMILLA]


class ChecklistPrompts(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.items = config.load_json(ARCHIVO, _semilla)
        self.hechos = set()   # ids tildados (solo durante esta sesión)
        self.editing = None   # id del punto que se está editando
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(self, text="Checklist para un buen prompt",
                     font=ctk.CTkFont(size=28, weight="bold")).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(self, text_color="gray60", anchor="w",
                     text="Repasalo antes de enviar un prompt. Sumá los puntos que vayas descubriendo."
                     ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        # ---- Formulario para agregar / editar ----
        card = ctk.CTkFrame(self, corner_radius=16)
        card.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        card.grid_columnconfigure(0, weight=1)
        self.e_texto = ctk.CTkEntry(card, placeholder_text="Nuevo punto (ej: Indicar el idioma de la respuesta)")
        self.e_texto.grid(row=0, column=0, sticky="ew", padx=(16, 8), pady=(16, 6))
        self.e_detalle = ctk.CTkEntry(card, placeholder_text="Detalle, ejemplo o dónde lo encontraste (opcional)")
        self.e_detalle.grid(row=1, column=0, sticky="ew", padx=(16, 8), pady=(0, 16))
        for e in (self.e_texto, self.e_detalle):
            e.bind("<Return>", lambda ev: self._submit())
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.grid(row=0, column=1, rowspan=2, padx=(0, 16))
        self.btn_add = ctk.CTkButton(btns, text="＋  Agregar", width=150, command=self._submit)
        self.btn_add.pack(pady=(0, 6))
        self.btn_cancel = ctk.CTkButton(btns, text="Cancelar edición", width=150, fg_color=GRIS,
                                        hover_color=GRIS_HOVER, command=self._cancel_edit)

        # ---- Lista ----
        box = ctk.CTkFrame(self, corner_radius=16)
        box.grid(row=3, column=0, sticky="nsew")
        box.grid_columnconfigure(0, weight=1)
        box.grid_rowconfigure(1, weight=1)
        head = ctk.CTkFrame(box, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 4))
        head.grid_columnconfigure(1, weight=1)
        self.prog_lbl = ctk.CTkLabel(head, text="", anchor="w")
        self.prog_lbl.grid(row=0, column=0, padx=(0, 12))
        self.bar = ctk.CTkProgressBar(head)
        self.bar.grid(row=0, column=1, sticky="ew")
        ctk.CTkButton(head, text="Desmarcar todo", width=130, fg_color=GRIS, hover_color=GRIS_HOVER,
                      command=self._reset).grid(row=0, column=2, padx=(12, 0))
        self.list = ctk.CTkScrollableFrame(box, fg_color="transparent")
        self.list.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 8))

        self._render()

    # ---------- Render ----------
    def _render(self):
        for w in self.list.winfo_children():
            w.destroy()
        for it in self.items:
            self._row(it)
        self._progress()

    def _row(self, it):
        row = ctk.CTkFrame(self.list, corner_radius=10, fg_color=("gray90", "gray20"))
        row.pack(fill="x", pady=4, padx=4)
        row.grid_columnconfigure(1, weight=1)
        hecho = it["id"] in self.hechos

        cb = ctk.CTkCheckBox(row, text="", width=28)
        cb.grid(row=0, column=0, rowspan=2, padx=(14, 4), pady=10)
        lbl = ctk.CTkLabel(row, text=it["texto"], anchor="w", justify="left", wraplength=470,
                           font=ctk.CTkFont(size=14, weight="bold"),
                           text_color=("gray50", "gray50") if hecho else ("gray10", "gray90"))
        detalle = it.get("detalle", "")
        lbl.grid(row=0, column=1, sticky="w", pady=(10, 0 if detalle else 10))
        if detalle:
            ctk.CTkLabel(row, text=detalle, anchor="w", justify="left", wraplength=470,
                         text_color="gray60").grid(row=1, column=1, sticky="w", pady=(0, 10))
        if hecho:
            cb.select()

        def toggle(i=it["id"], cb=cb, lbl=lbl):
            marcado = bool(cb.get())
            (self.hechos.add if marcado else self.hechos.discard)(i)
            lbl.configure(text_color=("gray50", "gray50") if marcado else ("gray10", "gray90"))
            self._progress()

        cb.configure(command=toggle)
        lbl.bind("<Button-1>", lambda e, c=cb: c.toggle())  # clic en el texto también tilda

        acciones = ctk.CTkFrame(row, fg_color="transparent")
        acciones.grid(row=0, column=2, rowspan=2, padx=(4, 10))
        ctk.CTkButton(acciones, text="✎", width=30, height=28, fg_color="transparent",
                      hover_color=GRIS, text_color=("gray10", "gray90"),
                      command=lambda i=it: self._edit(i)).pack(side="left")
        ctk.CTkButton(acciones, text="✕", width=30, height=28, fg_color="transparent",
                      hover_color="#B3402F", text_color=("gray10", "gray90"),
                      command=lambda i=it: self._delete(i)).pack(side="left")

    def _progress(self):
        total = len(self.items)
        hechos = len(self.hechos & {i["id"] for i in self.items})
        self.prog_lbl.configure(text=f"{hechos} de {total} puntos")
        self.bar.set(hechos / total if total else 0)

    # ---------- Acciones ----------
    def _submit(self):
        texto = self.e_texto.get().strip()
        if not texto:
            return
        detalle = self.e_detalle.get().strip()
        if self.editing:
            it = next((i for i in self.items if i["id"] == self.editing), None)
            if it:
                it["texto"], it["detalle"] = texto, detalle
        else:
            self.items.append({"id": uuid.uuid4().hex, "texto": texto, "detalle": detalle})
        config.save_json(ARCHIVO, self.items)
        self._cancel_edit()
        self._render()

    def _edit(self, it):
        self.editing = it["id"]
        self.e_texto.delete(0, "end")
        self.e_texto.insert(0, it["texto"])
        self.e_detalle.delete(0, "end")
        self.e_detalle.insert(0, it.get("detalle", ""))
        self.btn_add.configure(text="💾  Guardar cambios")
        self.btn_cancel.pack()
        self.e_texto.focus()

    def _cancel_edit(self):
        self.editing = None
        self.e_texto.delete(0, "end")
        self.e_detalle.delete(0, "end")
        self.btn_add.configure(text="＋  Agregar")
        self.btn_cancel.pack_forget()

    def _delete(self, it):
        if messagebox.askyesno("Eliminar punto", f"¿Eliminar «{it['texto']}»?"):
            self.items.remove(it)
            self.hechos.discard(it["id"])
            config.save_json(ARCHIVO, self.items)
            self._render()

    def _reset(self):
        self.hechos.clear()
        self._render()
