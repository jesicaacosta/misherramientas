import traceback
from pathlib import Path
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image
from tools.gemini_chat import GeminiChat

import theme
from splash import SplashScreen
from tools.pdf_a_png import PdfAPng
from tools.a_texto import ConvertidorTexto
from tools.medidas_estampa import MedidasEstampa
from tools.prompts import BibliotecaPrompts
from tools.checklist import ChecklistPrompts

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

TOOLS = [
    ("📄  PDF a PNG", PdfAPng),
    ("📝  Archivo a texto", ConvertidorTexto),
    ("📐  Medidas de estampa", MedidasEstampa),
    ("🧩  Prompts", BibliotecaPrompts),
    ("✅  Checklist de prompts", ChecklistPrompts),
    ("✨  Asistente Gemini", GeminiChat),
]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.withdraw()
        self.splash = SplashScreen(self)

        self.title("Mis Herramientas — by Klyro")
        self.geometry("1080x720")
        self.minsize(920, 620)
        self.configure(fg_color=theme.BG_MAIN)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---- Barra lateral ----
        sidebar = ctk.CTkFrame(
            self, width=255, corner_radius=0,
            fg_color=theme.BG_SIDEBAR, border_width=1, border_color=theme.BORDER_SUBTLE
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(100, weight=1)

        brand_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand_frame.grid(row=0, column=0, padx=20, pady=(26, 22), sticky="ew")

        assets_dir = Path(__file__).parent / "assets"
        logo_path = next(
            (assets_dir / f"logo_klyro{ext}" for ext in (".png", ".jpg", ".jpeg")
             if (assets_dir / f"logo_klyro{ext}").exists()),
            None
        )
        if logo_path:
            logo_img = ctk.CTkImage(Image.open(logo_path), size=(38, 38))
            ctk.CTkLabel(brand_frame, image=logo_img, text="").pack(side="left", padx=(0, 10))

        title_box = ctk.CTkFrame(brand_frame, fg_color="transparent")
        title_box.pack(side="left", fill="x")

        ctk.CTkLabel(
            title_box, text="Mis Herramientas",
            font=ctk.CTkFont(family="Segoe UI", size=17, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box, text="✦ BY KLYRO",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=theme.ACCENT_PINK
        ).pack(anchor="w")

        ctk.CTkFrame(sidebar, height=1, fg_color=theme.BORDER_SUBTLE).grid(
            row=1, column=0, padx=18, pady=(0, 14), sticky="ew"
        )

        # ---- Botones de herramientas ----
        self.buttons, self.views, self.tool_classes = {}, {}, {}
        for i, (name, cls) in enumerate(TOOLS, start=2):
            btn = ctk.CTkButton(
                sidebar, text=name, anchor="w", height=42, corner_radius=12,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                fg_color="transparent",
                text_color=theme.TEXT_SECONDARY,
                hover_color=theme.BG_ELEVATED,
                border_width=0,
                border_color=theme.BG_SIDEBAR,
                command=lambda n=name: self.show(n),
            )
            btn.grid(row=i, column=0, padx=14, pady=4, sticky="ew")
            self.buttons[name] = btn
            self.tool_classes[name] = cls

        # ---- Pie de barra lateral ----
        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.grid(row=101, column=0, padx=18, pady=18, sticky="ew")

        ctk.CTkOptionMenu(
            footer, values=["Oscuro", "Claro"], width=140,
            fg_color=theme.BG_ELEVATED,
            button_color=theme.ACCENT_VIOLET,
            button_hover_color=theme.ACCENT_PINK,
            command=lambda v: ctk.set_appearance_mode("dark" if v == "Oscuro" else "light"),
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            footer, text="Jesi Tech • Dev & Cyber",
            font=ctk.CTkFont(size=11), text_color=theme.TEXT_MUTED
        ).pack(anchor="w")

        # ---- Contenido ----
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=24, pady=24)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.show(TOOLS[0][0])
        self.after(1600, self._finalizar_carga)

    def _finalizar_carga(self):
        if self.splash and self.splash.winfo_exists():
            self.splash.destroy()
        self.deiconify()

    def show(self, name):
        if name not in self.views:
            view = self.tool_classes[name](self.content)
            view.grid(row=0, column=0, sticky="nsew")
            self.views[name] = view

        self.views[name].tkraise()
        for n, btn in self.buttons.items():
            if n == name:
                btn.configure(
                    fg_color=theme.BG_ACTIVE,
                    border_width=1,
                    border_color=theme.ACCENT_PINK,
                    text_color="#FFFFFF"
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    border_width=0,
                    border_color=theme.BG_SIDEBAR,
                    text_color=theme.TEXT_SECONDARY
                )


if __name__ == "__main__":
    try:
        App().mainloop()
    except Exception:
        messagebox.showerror("Error en Mis Herramientas", traceback.format_exc())