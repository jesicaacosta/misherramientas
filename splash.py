import customtkinter as ctk
from PIL import Image
from pathlib import Path

class SplashScreen(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        # Ocultar los bordes de la ventana y la barra de tareas de Windows
        self.overrideredirect(True)
        
        # Dimensiones del Splash
        self.ancho = 680
        self.alto = 390
        
        # Centrar en la pantalla del usuario
        x = (self.winfo_screenwidth() // 2) - (self.ancho // 2)
        y = (self.winfo_screenheight() // 2) - (self.alto // 2)
        self.geometry(f"{self.ancho}x{self.alto}+{x}+{y}")
        
        # Forzar que se muestre por encima de todo al iniciar
        self.attributes("-topmost", True)
        
        # 1. Cargar y mostrar la imagen de fondo con Pillow
        self.ruta_img = Path(__file__).parent / "assets" / "splash.png"
        
        if self.ruta_img.exists():
            # Abrir la imagen y transformarla al formato compatible con CTk
            img_original = Image.open(self.ruta_img)
            self.bg_image = ctk.CTkImage(
                light_image=img_original, 
                dark_image=img_original, 
                size=(self.ancho, self.alto)
            )
            # Usar un Label como contenedor de fondo
            self.lbl_fondo = ctk.CTkLabel(self, image=self.bg_image, text="")
            self.lbl_fondo.pack(fill="both", expand=True)
        else:
            # Fallback por si la imagen no se encuentra (Fondo oscuro degradado)
            self.lbl_fondo = ctk.CTkFrame(self, fg_color="#0A0416")
            self.lbl_fondo.pack(fill="both", expand=True)
            
            ctk.CTkLabel(
                self.lbl_fondo, text="MIS HERRAMIENTAS", 
                font=ctk.CTkFont(family="Arial", size=32, weight="bold"),
                text_color="#FFFFFF"
            ).place(relx=0.5, rely=0.4, anchor="center")
            
            ctk.CTkLabel(
                self.lbl_fondo, text="BY KLYRO", 
                font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
                text_color="#FF4B8B"
            ).place(relx=0.5, rely=0.52, anchor="center")

        # 2. Barra de carga animada (Progreso)
        self.barra_progreso = ctk.CTkProgressBar(
            self.lbl_fondo, 
            width=480, 
            height=5, 
            fg_color="#1F1535",       # Fondo de la barra
            progress_color="#FF4B8B"   # Color del progreso (fucsia/rosa de Klyro)
        )
        self.barra_progreso.place(relx=0.5, rely=0.82, anchor="center")
        self.barra_progreso.set(0) # Empezar en 0%

        # 3. Texto de estado dinámico
        self.lbl_estado = ctk.CTkLabel(
            self.lbl_fondo, 
            text="Iniciando aplicación...", 
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="#A59BB6"
        )
        self.lbl_estado.place(relx=0.5, rely=0.88, anchor="center")

        # 4. Iniciar la secuencia de animación
        self.pasos_carga = [
            (0.1, "Buscando actualizaciones..."),
            (0.3, "Cargando módulos internos..."),
            (0.5, "Conectando con base de datos local..."),
            (0.7, "Preparando entorno de herramientas..."),
            (0.9, "Iniciando interfaz gráfica..."),
            (1.0, "¡Todo listo!")
        ]
        self._animar_carga(0)

    def _animar_carga(self, indice):
        if indice < len(self.pasos_carga):
            progreso, texto = self.pasos_carga[indice]
            
            # Actualizar barra y texto
            self.barra_progreso.set(progreso)
            self.lbl_estado.configure(text=texto)
            
            # Simular tiempos de carga aleatorios o secuenciales entre pasos (ej: 250ms)
            self.after(300, lambda: self._animar_carga(indice + 1))