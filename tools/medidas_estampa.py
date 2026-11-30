import copy
import uuid
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

import config
from tools import estampa_core as core

ARCHIVO = "medidas.json"
GRIS = ("gray70", "gray30")
GRIS_HOVER = ("gray60", "gray40")
AZUL = ("#3B8ED0", "#1F6AA5")

# Valores de EJEMPLO: reemplazalos con tus medidas reales.
EJEMPLO = {
    "nombre": "Remera unisex (EJEMPLO: cargá tus medidas)",
    "pct_ancho": 55.0,
    "pct_alto": 50.0,
    "talles": [
        {"talle": "S", "ancho": 50.0, "largo": 69.0},
        {"talle": "M", "ancho": 53.0, "largo": 71.0},
        {"talle": "L", "ancho": 56.0, "largo": 73.0},
        {"talle": "XL", "ancho": 59.0, "largo": 75.0},
    ],
}


class MedidasEstampa(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.current_id = None
        self.diseno = None       # {"nombre", "w", "h"} en píxeles
        self.talle_rows = []     # filas de la pantalla de edición
        self.prendas = config.load_json(
            ARCHIVO, lambda: [dict(copy.deepcopy(EJEMPLO), id=uuid.uuid4().hex)])
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(self, text="Medidas de estampa", font=ctk.CTkFont(size=28, weight="bold")
                     ).grid(row=0, column=0, columnspan=2, sticky="w")
        ctk.CTkLabel(self, text_color="gray60", anchor="w",
                     text="La estampa máxima de cada talle, calculada según las medidas de cada prenda."
                     ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 16))

        # ---------- Izquierda: prendas ----------
        left = ctk.CTkFrame(self, width=270, corner_radius=16)
        left.grid(row=2, column=0, sticky="ns", padx=(0, 16))
        left.grid_propagate(False)
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(1, weight=1)
        ctk.CTkButton(left, text="＋  Nueva prenda", height=36, command=self._new
                      ).grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
        self.list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.list.grid(row=1, column=0, sticky="nsew", padx=4, pady=(0, 8))

        # ---------- Derecha: ver / editar ----------
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=2, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)
        self.ver = self._build_ver(right)
        self.editar = self._build_editar(right)
        for f in (self.ver, self.editar):
            f.grid(row=0, column=0, sticky="nsew")

        self._select(self.prendas[0]["id"] if self.prendas else None)

    # ======================= Pantalla 1: CONSULTAR =======================
    def _build_ver(self, parent):
        f = ctk.CTkFrame(parent, corner_radius=16)
        f.grid_columnconfigure(0, weight=1)
        f.grid_rowconfigure(3, weight=1)

        top = ctk.CTkFrame(f, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 0))
        top.grid_columnconfigure(0, weight=1)
        self.title_lbl = ctk.CTkLabel(top, text="", font=ctk.CTkFont(size=20, weight="bold"),
                                      anchor="w", justify="left", wraplength=440)
        self.title_lbl.grid(row=0, column=0, sticky="w")
        self.btn_edit = ctk.CTkButton(top, text="✏️  Editar medidas", width=150, fg_color=GRIS,
                                      hover_color=GRIS_HOVER, command=self._go_edit)
        self.btn_edit.grid(row=0, column=1, padx=(10, 0))

        self.regla_lbl = ctk.CTkLabel(f, text="", anchor="w", text_color="gray60")
        self.regla_lbl.grid(row=1, column=0, sticky="w", padx=20, pady=(2, 0))

        dis = ctk.CTkFrame(f, fg_color="transparent")
        dis.grid(row=2, column=0, sticky="ew", padx=20, pady=(12, 8))
        dis.grid_columnconfigure(1, weight=1)
        ctk.CTkButton(dis, text="🖼️  Cargar mi diseño (opcional)", command=self._cargar_diseno
                      ).grid(row=0, column=0)
        self.dis_lbl = ctk.CTkLabel(
            dis, anchor="w", justify="left", wraplength=360, text_color="gray60",
            text="Cargá tu PNG para ver a qué tamaño queda y con cuántos DPI.")
        self.dis_lbl.grid(row=0, column=1, sticky="w", padx=12)
        self.btn_quitar = ctk.CTkButton(dis, text="Quitar", width=70, fg_color=GRIS,
                                        hover_color=GRIS_HOVER, command=self._quitar_diseno)

        self.tabla = ctk.CTkScrollableFrame(f, fg_color="transparent")
        self.tabla.grid(row=3, column=0, sticky="nsew", padx=14)

        ctk.CTkButton(f, text="📋  Copiar medidas", width=170, height=38,
                      font=ctk.CTkFont(size=14, weight="bold"), command=self._copiar
                      ).grid(row=4, column=0, sticky="w", padx=20, pady=(10, 0))
        self.status = ctk.CTkLabel(f, text="", anchor="w", justify="left", wraplength=620)
        self.status.grid(row=5, column=0, sticky="ew", padx=20, pady=(8, 16))
        return f

    # ======================= Pantalla 2: EDITAR =======================
    def _build_editar(self, parent):
        f = ctk.CTkFrame(parent, corner_radius=16, border_width=2, border_color=AZUL)
        f.grid_columnconfigure(0, weight=1)
        f.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(f, text="✏️  Editando prenda", font=ctk.CTkFont(size=20, weight="bold"),
                     anchor="w").grid(row=0, column=0, sticky="w", padx=20, pady=(18, 8))
        self.name_entry = ctk.CTkEntry(f, placeholder_text="Nombre de la prenda (ej: Remera oversize)")
        self.name_entry.grid(row=1, column=0, sticky="ew", padx=20)

        # Porcentajes
        pct = ctk.CTkFrame(f, fg_color="transparent")
        pct.grid(row=2, column=0, sticky="w", padx=20, pady=(12, 0))
        ctk.CTkLabel(pct, text="Estampa máxima =").pack(side="left")
        self.e_pa = ctk.CTkEntry(pct, width=64)
        self.e_pa.pack(side="left", padx=6)
        ctk.CTkLabel(pct, text="% del ancho   ×").pack(side="left")
        self.e_ph = ctk.CTkEntry(pct, width=64)
        self.e_ph.pack(side="left", padx=6)
        ctk.CTkLabel(pct, text="% del largo de la prenda").pack(side="left")

        # Calibrar
        cal = ctk.CTkFrame(f, corner_radius=10, fg_color=("gray90", "gray20"))
        cal.grid(row=3, column=0, sticky="ew", padx=20, pady=(12, 0))
        ctk.CTkLabel(cal, anchor="w", text_color="gray60",
                     text="¿No sabés los %? Calculalos con la caja que ya usás en un talle:"
                     ).pack(anchor="w", padx=12, pady=(10, 4))
        fila = ctk.CTkFrame(cal, fg_color="transparent")
        fila.pack(anchor="w", padx=12, pady=(0, 10))
        self.cal_talle = ctk.CTkEntry(fila, width=80, placeholder_text="Talle")
        self.cal_w = ctk.CTkEntry(fila, width=100, placeholder_text="Ancho (cm)")
        self.cal_h = ctk.CTkEntry(fila, width=100, placeholder_text="Alto (cm)")
        self.cal_talle.pack(side="left")
        self.cal_w.pack(side="left", padx=(8, 4))
        ctk.CTkLabel(fila, text="×").pack(side="left")
        self.cal_h.pack(side="left", padx=4)
        ctk.CTkButton(fila, text="Calcular %", width=100, command=self._calibrar
                      ).pack(side="left", padx=(8, 0))

        # Tabla de talles
        head = ctk.CTkFrame(f, fg_color="transparent")
        head.grid(row=4, column=0, sticky="ew", padx=20, pady=(14, 0))
        head.grid_columnconfigure((0, 1, 2), weight=1, uniform="t")
        for c, txt in enumerate(("Talle", "Ancho (cm, prenda plana)", "Largo (cm)")):
            ctk.CTkLabel(head, text=txt, anchor="w", font=ctk.CTkFont(weight="bold")
                         ).grid(row=0, column=c, sticky="w", padx=8)
        ctk.CTkLabel(head, text="", width=34).grid(row=0, column=3)
        self.talles_frame = ctk.CTkScrollableFrame(f, fg_color="transparent")
        self.talles_frame.grid(row=5, column=0, sticky="nsew", padx=14)
        ctk.CTkButton(f, text="＋  Agregar talle", width=140, fg_color=GRIS, hover_color=GRIS_HOVER,
                      command=self._add_talle_row).grid(row=6, column=0, sticky="w", padx=20, pady=(8, 0))

        acciones = ctk.CTkFrame(f, fg_color="transparent")
        acciones.grid(row=7, column=0, sticky="w", padx=20, pady=(12, 0))
        ctk.CTkButton(acciones, text="💾  Guardar", width=120, height=36, command=self._save_edit
                      ).pack(side="left", padx=(0, 8))
        for txt, cmd in (("Cancelar", self._cancel), ("Duplicar", self._duplicate)):
            ctk.CTkButton(acciones, text=txt, width=100, height=36, fg_color=GRIS,
                          hover_color=GRIS_HOVER, command=cmd).pack(side="left", padx=4)
        ctk.CTkButton(acciones, text="Eliminar", width=100, height=36, fg_color="#B3402F",
                      hover_color="#8F3224", command=self._delete).pack(side="left", padx=4)
        self.edit_status = ctk.CTkLabel(f, text="", anchor="w", justify="left", wraplength=620)
        self.edit_status.grid(row=8, column=0, sticky="ew", padx=20, pady=(8, 14))
        return f

    # ======================= Lista y selección =======================
    def _current(self):
        return next((p for p in self.prendas if p["id"] == self.current_id), None)

    def _guardar_todo(self):
        config.save_json(ARCHIVO, self.prendas)

    def _refresh_list(self):
        for w in self.list.winfo_children():
            w.destroy()
        for p in self.prendas:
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
        self.title_lbl.configure(
            text=p["nombre"] if p else "No hay prendas todavía. Creá una con «＋ Nueva prenda».")
        self.btn_edit.configure(state="normal" if p else "disabled")
        self.status.configure(text="")
        self._refresh_list()
        self._render_tabla()
        self.ver.tkraise()

    # ======================= Consultar =======================
    def _fila(self, celdas, header=False, par=False):
        color = "transparent" if header else (("gray90", "gray20") if par else ("gray94", "gray17"))
        fr = ctk.CTkFrame(self.tabla, corner_radius=8, fg_color=color)
        fr.pack(fill="x", pady=2, padx=2)
        for c, txt in enumerate(celdas):
            fr.grid_columnconfigure(c, weight=1, uniform="c")
            resaltar = (not header) and c == 2
            ctk.CTkLabel(
                fr, text=txt, anchor="w",
                font=ctk.CTkFont(size=15 if resaltar else 13,
                                 weight="bold" if (header or resaltar) else "normal"),
                text_color=("gray40", "gray60") if header else ("gray10", "gray90"),
            ).grid(row=0, column=c, sticky="w", padx=12, pady=8)

    def _render_tabla(self):
        for w in self.tabla.winfo_children():
            w.destroy()
        p = self._current()
        if not p:
            self.regla_lbl.configure(text="")
            return
        self.regla_lbl.configure(
            text=f"Estampa máxima = {core.fmt(p['pct_ancho'])}% del ancho × "
                 f"{core.fmt(p['pct_alto'])}% del largo de la prenda")
        con = self.diseno is not None
        cols = ["Talle", "Prenda: ancho × largo", "Estampa máxima (cm)"]
        if con:
            cols += ["Tu diseño (cm)", "Calidad"]
        self._fila(cols, header=True)
        if not p["talles"]:
            ctk.CTkLabel(self.tabla, text="Todavía no cargaste talles. Tocá «Editar medidas».",
                         text_color="gray60").pack(anchor="w", padx=12, pady=10)
        for i, t in enumerate(p["talles"]):
            cw, ch = core.caja_maxima(p, t)
            celdas = [t["talle"], f"{core.fmt(t['ancho'])} × {core.fmt(t['largo'])} cm",
                      f"{core.fmt(cw)} × {core.fmt(ch)} cm"]
            if con:
                w, h = core.ajustar(cw, ch, self.diseno["w"], self.diseno["h"])
                d = core.dpi(self.diseno["w"], w)
                celdas += [f"{core.fmt(w)} × {core.fmt(h)} cm", f"{core.icono_calidad(d)} {round(d)} DPI"]
            self._fila(celdas, par=i % 2 == 0)

    def _cargar_diseno(self):
        path = filedialog.askopenfilename(
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp"), ("Todos", "*.*")])
        if not path:
            return
        try:
            with Image.open(path) as im:
                if im.mode == "P" and "transparency" in im.info:
                    im = im.convert("RGBA")
                w, h = im.size
                recortado = False
                if "A" in im.getbands():  # si hay transparencia, mido solo lo que se ve
                    bbox = im.getchannel("A").getbbox()
                    if bbox:
                        recortado = bbox != (0, 0, im.size[0], im.size[1])
                        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        except Exception as e:
            self.status.configure(text=f"⚠️ No pude abrir la imagen: {e}")
            return
        self.diseno = {"nombre": Path(path).name, "w": w, "h": h}
        extra = " (medido sobre lo visible, sin márgenes transparentes)" if recortado else ""
        self.dis_lbl.configure(text=f"{Path(path).name} — {w} × {h} px{extra}", text_color=("gray10", "gray90"))
        self.btn_quitar.grid(row=0, column=2)
        self.status.configure(text="✅ 300 DPI o más es lo ideal; menos de 150 se va a ver pixelado.")
        self._render_tabla()

    def _quitar_diseno(self):
        self.diseno = None
        self.dis_lbl.configure(text="Cargá tu PNG para ver a qué tamaño queda y con cuántos DPI.",
                               text_color="gray60")
        self.btn_quitar.grid_remove()
        self.status.configure(text="")
        self._render_tabla()

    def _copiar(self):
        p = self._current()
        if not p:
            return
        self.clipboard_clear()
        self.clipboard_append(core.tabla_texto(p, self.diseno))
        self.status.configure(text="📋 Medidas copiadas, listas para pegar en el mensaje a la imprenta.")

    # ======================= Editar =======================
    def _go_edit(self):
        p = self._current()
        if not p:
            return
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, p["nombre"])
        for e, v in ((self.e_pa, p["pct_ancho"]), (self.e_ph, p["pct_alto"])):
            e.delete(0, "end")
            e.insert(0, core.fmt(v))
        for e in (self.cal_talle, self.cal_w, self.cal_h):
            e.delete(0, "end")
        for fila in self.talle_rows:
            fila[0].destroy()
        self.talle_rows = []
        for t in p["talles"] or [None]:
            self._add_talle_row(t)
        self.edit_status.configure(text="")
        self.editar.tkraise()

    def _add_talle_row(self, t=None):
        fr = ctk.CTkFrame(self.talles_frame, fg_color="transparent")
        fr.pack(fill="x", pady=3)
        fr.grid_columnconfigure((0, 1, 2), weight=1, uniform="t")
        et = ctk.CTkEntry(fr, placeholder_text="ej: M")
        ea = ctk.CTkEntry(fr, placeholder_text="ej: 53")
        el = ctk.CTkEntry(fr, placeholder_text="ej: 71")
        for c, e in enumerate((et, ea, el)):
            e.grid(row=0, column=c, sticky="ew", padx=4)
        fila = (fr, et, ea, el)
        ctk.CTkButton(fr, text="✕", width=30, fg_color="transparent", hover_color="#B3402F",
                      text_color=("gray10", "gray90"), command=lambda: self._del_talle_row(fila)
                      ).grid(row=0, column=3, padx=(4, 0))
        if t:
            et.insert(0, t["talle"])
            ea.insert(0, core.fmt(t["ancho"]))
            el.insert(0, core.fmt(t["largo"]))
        self.talle_rows.append(fila)

    def _del_talle_row(self, fila):
        fila[0].destroy()
        self.talle_rows.remove(fila)

    def _calibrar(self):
        try:
            nombre = self.cal_talle.get().strip().lower()
            fila = next((r for r in self.talle_rows if r[1].get().strip().lower() == nombre), None)
            if not nombre or not fila:
                raise ValueError("escribí un talle que exista en la tabla de abajo")
            ancho, largo = core.num(fila[2].get()), core.num(fila[3].get())
            cw, ch = core.num(self.cal_w.get()), core.num(self.cal_h.get())
        except ValueError as e:
            self.edit_status.configure(text=f"⚠️ {e}")
            return
        for e, v in ((self.e_pa, cw / ancho * 100), (self.e_ph, ch / largo * 100)):
            e.delete(0, "end")
            e.insert(0, core.fmt(v))
        self.edit_status.configure(text="✅ Porcentajes calculados. Tocá Guardar para aplicarlos.")

    def _save_edit(self):
        p = self._current()
        if not p:
            return
        try:
            pa, ph = core.num(self.e_pa.get()), core.num(self.e_ph.get())
            if pa > 100 or ph > 100:
                raise ValueError("los porcentajes no pueden superar 100")
            talles = []
            for _, et, ea, el in self.talle_rows:
                nombre = et.get().strip()
                if not (nombre or ea.get().strip() or el.get().strip()):
                    continue  # fila vacía
                if not nombre:
                    raise ValueError("a una fila le falta el nombre del talle")
                talles.append({"talle": nombre, "ancho": core.num(ea.get()), "largo": core.num(el.get())})
            if not talles:
                raise ValueError("cargá al menos un talle")
        except ValueError as e:
            self.edit_status.configure(text=f"⚠️ Revisá los datos: {e}.")
            return
        p.update(nombre=self.name_entry.get().strip() or "Sin nombre",
                 pct_ancho=pa, pct_alto=ph, talles=talles)
        self._guardar_todo()
        self._select(p["id"])
        self.status.configure(text="💾 Guardado.")

    def _cancel(self):
        p = self._current()
        if p and not p["talles"]:  # prenda nueva que no llegó a cargarse
            self.prendas.remove(p)
            self._guardar_todo()
            self._select(self.prendas[0]["id"] if self.prendas else None)
        else:
            self.ver.tkraise()

    def _new(self):
        p = {"id": uuid.uuid4().hex, "nombre": "Nueva prenda",
             "pct_ancho": 55.0, "pct_alto": 50.0, "talles": []}
        self.prendas.insert(0, p)
        self._guardar_todo()
        self._select(p["id"])
        self._go_edit()
        self.name_entry.focus()
        self.name_entry.select_range(0, "end")

    def _duplicate(self):
        p = self._current()
        if not p:
            return
        copia = copy.deepcopy(p)
        copia.update(id=uuid.uuid4().hex, nombre=p["nombre"] + " (copia)")
        self.prendas.insert(0, copia)
        self._guardar_todo()
        self._select(copia["id"])
        self._go_edit()

    def _delete(self):
        p = self._current()
        if not p or not messagebox.askyesno("Eliminar", f"¿Eliminar «{p['nombre']}»?"):
            return
        self.prendas.remove(p)
        self._guardar_todo()
        self._select(self.prendas[0]["id"] if self.prendas else None)
