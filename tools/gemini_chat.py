import threading
import customtkinter as ctk
from google import genai
from google.genai import types

import config
import theme


class GeminiChat(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.client = None
        self.chat_session = None

        # ---- Cabecera + Configuración de API Key ----
        header = ctk.CTkFrame(
            self, fg_color=theme.BG_SIDEBAR,
            border_width=1, border_color=theme.BORDER_SUBTLE, corner_radius=14
        )
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        header.grid_columnconfigure(1, weight=1)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.grid(row=0, column=0, padx=18, pady=14, sticky="w")

        ctk.CTkLabel(
            title_box, text="✨  Asistente Gemini",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).pack(anchor="w")

        self.lbl_status = ctk.CTkLabel(
            title_box, text="● Sin conectar",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=theme.ACCENT_PINK
        )
        self.lbl_status.pack(anchor="w")

        # Controles derecha (Selector de modelo + API Key)
        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.grid(row=0, column=1, padx=18, pady=14, sticky="e")

        self.model_var = ctk.StringVar(value="gemini-2.5-flash")
        self.model_menu = ctk.CTkOptionMenu(
            controls,
            values=["gemini-2.5-flash", "gemini-2.5-pro"],
            variable=self.model_var,
            width=165,
            fg_color=theme.BG_ELEVATED,
            button_color=theme.ACCENT_VIOLET,
            button_hover_color=theme.ACCENT_PINK,
            command=lambda _: self._reiniciar_chat()
        )
        self.model_menu.pack(side="left", padx=(0, 8))

        self.entry_key = ctk.CTkEntry(
            controls, width=210, show="•",
            placeholder_text="Pegá tu Gemini API Key...",
            fg_color=theme.BG_ELEVATED,
            border_color=theme.BORDER_SUBTLE
        )
        self.entry_key.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            controls, text="Conectar", width=90,
            fg_color=theme.ACCENT_VIOLET,
            hover_color=theme.ACCENT_PINK_HOT,
            command=self._guardar_y_conectar
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            controls, text="Limpiar", width=75,
            fg_color=theme.BG_ELEVATED,
            hover_color=theme.BG_ACTIVE,
            border_width=1, border_color=theme.BORDER_SUBTLE,
            command=self._limpiar_historial
        ).pack(side="left")

        # ---- Área de conversación ----
        self.chat_box = ctk.CTkTextbox(
            self, wrap="word",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            fg_color=theme.BG_SIDEBAR,
            border_width=1, border_color=theme.BORDER_SUBTLE,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=14
        )
        self.chat_box.grid(row=1, column=0, sticky="nsew", pady=(0, 14))
        self.chat_box.configure(state="disabled")

        # Tags de color para diferenciar usuario, Gemini y sistema
        self.chat_box._textbox.tag_config("user_tag", foreground=theme.ACCENT_PINK, font=("Segoe UI", 13, "bold"))
        self.chat_box._textbox.tag_config("ai_tag", foreground=theme.ACCENT_VIOLET, font=("Segoe UI", 13, "bold"))
        self.chat_box._textbox.tag_config("sys_tag", foreground=theme.TEXT_MUTED, font=("Segoe UI", 12, "italic"))

        # ---- Barra inferior de envío ----
        input_frame = ctk.CTkFrame(
            self, fg_color=theme.BG_SIDEBAR,
            border_width=1, border_color=theme.BORDER_SUBTLE, corner_radius=14
        )
        input_frame.grid(row=2, column=0, sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)

        self.entry_msg = ctk.CTkEntry(
            input_frame, height=44,
            placeholder_text="Escribí tu consulta para Gemini (Enter para enviar)...",
            fg_color=theme.BG_ELEVATED,
            border_color=theme.BORDER_SUBTLE,
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self.entry_msg.grid(row=0, column=0, padx=(12, 8), pady=10, sticky="ew")
        self.entry_msg.bind("<Return>", lambda _: self._enviar())

        self.btn_send = ctk.CTkButton(
            input_frame, text="Enviar  ➤", width=110, height=44,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=theme.ACCENT_PINK_HOT,
            hover_color=theme.ACCENT_VIOLET,
            command=self._enviar
        )
        self.btn_send.grid(row=0, column=1, padx=(0, 12), pady=10)

        # Cargar API key guardada si existe
        saved_key = config.get("gemini_api_key", "")
        if saved_key:
            self.entry_key.insert(0, saved_key)
            self._conectar(saved_key)
        else:
            self._agregar_mensaje(
                "Sistema",
                "Ingresá tu API Key de Google AI Studio arriba y hacé clic en 'Conectar' para empezar.\n",
                "sys_tag"
            )

    def _guardar_y_conectar(self):
        api_key = self.entry_key.get().strip()
        if not api_key:
            self._agregar_mensaje("Sistema", "⚠️ Pegá una API Key válida primero.\n", "sys_tag")
            return
        config.set("gemini_api_key", api_key)
        self._conectar(api_key)

    def _conectar(self, api_key: str):
        try:
            self.client = genai.Client(api_key=api_key)
            self._reiniciar_chat(silencioso=True)
            self.lbl_status.configure(text="● Conectado a tu cuenta", text_color="#4ADE80")
            self._agregar_mensaje(
                "Sistema",
                f"Conectado correctamente usando {self.model_var.get()}.\n",
                "sys_tag"
            )
        except Exception as e:
            self.client = None
            self.lbl_status.configure(text="● Error de conexión", text_color="#F87171")
            self._agregar_mensaje("Sistema", f"❌ No se pudo conectar: {e}\n", "sys_tag")

    def _reiniciar_chat(self, silencioso=False):
        if not self.client:
            return
        self.chat_session = self.client.chats.create(
            model=self.model_var.get(),
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Sos el asistente integrado dentro de 'Mis Herramientas by Klyro', "
                    "la suite personal de productividad, desarrollo y diseño de Jesica. "
                    "Respondé en español de forma clara, directa y útil."
                )
            )
        )
        if not silencioso:
            self._agregar_mensaje(
                "Sistema",
                f"🔄 Sesión reiniciada con modelo {self.model_var.get()}.\n",
                "sys_tag"
            )

    def _limpiar_historial(self):
        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.configure(state="disabled")
        self._reiniciar_chat(silencioso=True)

    def _agregar_mensaje(self, autor: str, texto: str, tag: str):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"{autor}: ", tag)
        self.chat_box.insert("end", f"{texto}\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def _enviar(self):
        mensaje = self.entry_msg.get().strip()
        if not mensaje:
            return
        if not self.chat_session:
            self._agregar_mensaje("Sistema", "⚠️ Conectá tu API Key antes de enviar mensajes.\n", "sys_tag")
            return

        self.entry_msg.delete(0, "end")
        self._agregar_mensaje("Vos", mensaje, "user_tag")
        self.btn_send.configure(state="disabled", text="Pensando...")

        threading.Thread(target=self._consultar_gemini, args=(mensaje,), daemon=True).start()

    def _consultar_gemini(self, mensaje: str):
        try:
            respuesta = self.chat_session.send_message(mensaje)
            texto_final = respuesta.text or "(Sin respuesta de texto)"
            self.after(0, lambda: self._mostrar_respuesta(texto_final))
        except Exception as e:
            self.after(0, lambda: self._mostrar_respuesta(f"❌ Error al consultar Gemini: {e}", es_error=True))

    def _mostrar_respuesta(self, texto: str, es_error=False):
        tag = "sys_tag" if es_error else "ai_tag"
        autor = "Sistema" if es_error else "Gemini"
        self._agregar_mensaje(autor, f"{texto}\n", tag)
        self.btn_send.configure(state="normal", text="Enviar  ➤")