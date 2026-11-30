import customtkinter as ctk
from PIL import Image
from pathlib import Path
import theme


class SplashScreen(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.overrideredirect(True)
        self.ancho = 680
        self.alto = 390

        x = (self.winfo_screenwidth() // 2) - (self.ancho // 2)
        y = (self.winfo_screenheight() // 2) - (self.alto // 2)
        self.geometry(f"{self.ancho}x{self.alto}+{x}+{y}")
        self.attributes("-topmost", True)

        assets_dir = Path(__file__).parent / "assets"
        ruta_img = next(
            (assets_dir / f"splash{ext}" for ext in (".png", ".jpg", ".jpeg")
             if (assets_dir / f"splash{ext}").exists()),
            None
        )

        if ruta_img:
            img_original = Image.open(ruta_img)
            self.bg_image = ctk.CTkImage(
                light_image=img_original,
                dark_image=img_original,
                size=(self.ancho, self.alto)
            )
            self.lbl_fondo = ctk.CTkLabel(self, image=self.bg_image, text="")
            self.lbl_fondo.pack(fill="both", expand=True)
        else:
            self.lbl_fondo = ctk.CTkFrame(
                self, fg_color=theme.BG_MAIN, corner_radius=0,
                border_width=1, border_color=theme.BORDER_SUBTLE
            )
            self.lbl_fondo.pack(fill="both", expand=True)

            ctk.CTkLabel(
                self.lbl_fondo, text="MIS HERRAMIENTAS",
                font=ctk.CTkFont(family="Segoe UI", size=30, weight="bold"),
                text_color=theme.TEXT_PRIMARY
            ).place(relx=0.5, rely=0.38, anchor="center")

            ctk.CTkLabel(
                self.lbl_fondo, text="✦ BY KLYRO",
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text_color=theme.ACCENT_PINK
            ).place(relx=0.5, rely=0.50, anchor="center")

        self.barra_progreso = ctk.CTkProgressBar(
            self.lbl_fondo, width=480, height=5,
            fg_color=theme.BG_ELEVATED,
            progress_color=theme.ACCENT_PINK_HOT
        )
        self.barra_progreso.place(relx=0.5, rely=0.82, anchor="center")
        self.barra_progreso.set(0)

        self.lbl_estado = ctk.CTkLabel(
            self.lbl_fondo, text="Iniciando aplicación...",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=theme.TEXT_SECONDARY
        )
        self.lbl_estado.place(relx=0.5, rely=0.88, anchor="center")

        self.deiconify()
        self.lift()
        self.update()

        self.pasos_carga = [
            (0.15, "Inicializando entorno Klyro..."),
            (0.40, "Cargando módulos de productividad..."),
            (0.65, "Verificando configuración local..."),
            (0.90, "Preparando interfaz..."),
            (1.00, "¡Listo!")
        ]
        self._animar_carga(0)

    def _animar_carga(self, indice):
        if indice < len(self.pasos_carga) and self.winfo_exists():
            progreso, texto = self.pasos_carga[indice]
            self.barra_progreso.set(progreso)
            self.lbl_estado.configure(text=texto)
            self.after(280, lambda: self._animar_carga(indice + 1))