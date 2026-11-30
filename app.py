import customtkinter as ctk

from tools.pdf_a_png import PdfAPng
from tools.a_texto import ConvertidorTexto
from tools.medidas_estampa import MedidasEstampa
from tools.prompts import BibliotecaPrompts
from tools.checklist import ChecklistPrompts
# from tools.gemini_chat import GeminiChat  # en standby

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Para agregar una herramienta nueva: crear su clase en /tools y sumarla acá.
TOOLS = [
    ("📄  PDF a PNG", PdfAPng),
    ("📝  Archivo a texto", ConvertidorTexto),
    ("📐  Medidas de estampa", MedidasEstampa),
    ("🧩  Prompts", BibliotecaPrompts),
    ("✅  Checklist de prompts", ChecklistPrompts),
    # ("✨  Chat con Gemini", GeminiChat),  # en standby
]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Mis Herramientas")
        self.geometry("1050x700")
        self.minsize(900, 600)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---- Barra lateral ----
        sidebar = ctk.CTkFrame(self, width=240, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(100, weight=1)

        ctk.CTkLabel(
            sidebar, text="🧰  Mis Herramientas",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(28, 24), sticky="w")

        # ---- Contenido ----
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=24, pady=24)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.buttons, self.views = {}, {}
        for i, (name, cls) in enumerate(TOOLS, start=1):
            btn = ctk.CTkButton(
                sidebar, text=name, anchor="w", height=40, corner_radius=10,
                fg_color="transparent", text_color=("gray10", "gray90"),
                hover_color=("gray80", "gray25"),
                command=lambda n=name: self.show(n),
            )
            btn.grid(row=i, column=0, padx=14, pady=3, sticky="ew")
            self.buttons[name] = btn

            view = cls(self.content)
            view.grid(row=0, column=0, sticky="nsew")
            self.views[name] = view

        # ---- Tema ----
        ctk.CTkOptionMenu(
            sidebar, values=["Oscuro", "Claro"], width=140,
            command=lambda v: ctk.set_appearance_mode("dark" if v == "Oscuro" else "light"),
        ).grid(row=101, column=0, padx=20, pady=20, sticky="w")

        self.show(TOOLS[0][0])

    def show(self, name):
        self.views[name].tkraise()
        for n, btn in self.buttons.items():
            btn.configure(fg_color=("gray85", "gray20") if n == name else "transparent")


if __name__ == "__main__":
    App().mainloop()
