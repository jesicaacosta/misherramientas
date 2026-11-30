import os
import threading

import customtkinter as ctk

import config

DEFAULT_MODEL = "gemini-2.5-flash"


class GeminiChat(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.chat = None
        self.busy = False
        self.typing = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(self, text="Chat con Gemini", font=ctk.CTkFont(size=28, weight="bold")
                     ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        # ---- Ajustes ----
        bar = ctk.CTkFrame(self, corner_radius=12)
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        bar.grid_columnconfigure(0, weight=1)
        self.key_entry = ctk.CTkEntry(bar, placeholder_text="Pegá tu API key de Gemini", show="•")
        self.key_entry.grid(row=0, column=0, sticky="ew", padx=(12, 6), pady=12)
        saved = config.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
        if saved:
            self.key_entry.insert(0, saved)
        self.model_entry = ctk.CTkEntry(bar, width=170)
        self.model_entry.insert(0, config.get("gemini_model", DEFAULT_MODEL))
        self.model_entry.grid(row=0, column=1, padx=6, pady=12)
        ctk.CTkButton(bar, text="Guardar", width=80, command=self._save_settings
                      ).grid(row=0, column=2, padx=6, pady=12)
        ctk.CTkButton(bar, text="Nueva charla", width=110, fg_color=("gray70", "gray30"),
                      hover_color=("gray60", "gray40"), command=self._reset
                      ).grid(row=0, column=3, padx=(6, 12), pady=12)

        # ---- Mensajes ----
        self.messages = ctk.CTkScrollableFrame(self, corner_radius=12)
        self.messages.grid(row=2, column=0, sticky="nsew")
        self._bubble("¡Hola! Pegá tu API key arriba (una sola vez) y empezamos a charlar.", "gemini")

        # ---- Entrada ----
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=3, column=0, sticky="ew", pady=(12, 0))
        row.grid_columnconfigure(0, weight=1)
        self.input = ctk.CTkEntry(row, height=44, corner_radius=22,
                                  placeholder_text="Escribí tu mensaje y presioná Enter…")
        self.input.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.input.bind("<Return>", self._send)
        ctk.CTkButton(row, text="Enviar", width=90, height=44, corner_radius=22,
                      command=self._send).grid(row=0, column=1)

    # ---------- Utilidades ----------
    def _bubble(self, text, who):
        row = ctk.CTkFrame(self.messages, fg_color="transparent")
        row.pack(fill="x", pady=4)
        user = who == "user"
        lbl = ctk.CTkLabel(
            row, text=text, wraplength=560, justify="left", corner_radius=14,
            fg_color=("#3B8ED0", "#1F6AA5") if user else ("gray85", "gray22"),
            text_color="white" if user else ("gray10", "gray90"),
            padx=14, pady=10,
        )
        lbl.pack(side="right" if user else "left", padx=6)
        self.after(60, lambda: self.messages._parent_canvas.yview_moveto(1.0))
        return lbl

    def _save_settings(self):
        config.set("gemini_api_key", self.key_entry.get().strip())
        config.set("gemini_model", self.model_entry.get().strip() or DEFAULT_MODEL)
        self.chat = None  # fuerza a recrear la conversación con los nuevos datos
        self._bubble("Ajustes guardados ✅", "gemini")

    def _reset(self):
        self.chat = None
        for w in self.messages.winfo_children():
            w.destroy()
        self._bubble("Nueva conversación. ¿En qué te ayudo?", "gemini")

    def _ensure_chat(self):
        if self.chat:
            return True
        key = self.key_entry.get().strip() or os.environ.get("GEMINI_API_KEY", "")
        if not key:
            self._bubble("⚠️ Falta la API key.", "gemini")
            return False
        try:
            from google import genai
        except ImportError:
            self._bubble("⚠️ Falta instalar la librería: pip install google-genai", "gemini")
            return False
        self.client = genai.Client(api_key=key)
        model = self.model_entry.get().strip() or DEFAULT_MODEL
        self.chat = self.client.chats.create(model=model)
        return True

    # ---------- Envío ----------
    def _send(self, event=None):
        text = self.input.get().strip()
        if not text or self.busy or not self._ensure_chat():
            return
        self.input.delete(0, "end")
        self._bubble(text, "user")
        self.typing = self._bubble("Escribiendo…", "gemini")
        self.busy = True
        threading.Thread(target=self._worker, args=(text,), daemon=True).start()

    def _worker(self, text):
        try:
            reply = self.chat.send_message(text).text or "(respuesta vacía)"
        except Exception as e:
            reply = f"⚠️ Error: {e}"
        self.after(0, self._show_reply, reply)

    def _show_reply(self, reply):
        self.typing.configure(text=reply)
        self.busy = False
        self.messages._parent_canvas.yview_moveto(1.0)
