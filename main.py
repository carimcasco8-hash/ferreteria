import os
import customtkinter as ctk
from views.login import LoginWindow
from views.caja import CajaWindow
from database.database import Database

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Ventas - Generations")
        self.minsize(1024, 600)
        self.attributes("-fullscreen", True)

        # Icono de la aplicación
        icono = os.path.join(os.path.dirname(__file__), "assets", "LOGO.ico")
        if os.path.exists(icono):
            try:
                self.iconbitmap(icono)
            except Exception:
                pass

        # Backup automático al iniciar
        Database.crear_backup()

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Control-q>", lambda e: self.quit())
        self.bind("<Escape>", lambda e: self.attributes("-fullscreen", False))

        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.show_login()

    def toggle_fullscreen(self, event=None):
        self.attributes("-fullscreen", not self.attributes("-fullscreen"))

    def show_login(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        LoginWindow(self.main_frame, self)

    def show_caja(self, usuario):
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        CajaWindow(self.main_frame, self, usuario)

if __name__ == "__main__":
    app = App()
    app.mainloop()
