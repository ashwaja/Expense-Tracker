"""Login view used by the main application."""
import customtkinter as ctk
from tkinter import messagebox
from auth import login_user


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login, show_register):
        super().__init__(master, fg_color="transparent")
        self.on_login = on_login
        card = ctk.CTkFrame(self, width=430, corner_radius=18)
        card.pack(expand=True)
        ctk.CTkLabel(card, text="Welcome back", font=ctk.CTkFont(size=27, weight="bold")).pack(pady=(48, 5))
        ctk.CTkLabel(card, text="Sign in to your financial workspace.", text_color="gray").pack(pady=(0, 28))
        ctk.CTkLabel(card, text="Email address", anchor="w").pack(fill="x", padx=42, pady=(8, 3))
        self.email = ctk.CTkEntry(card, width=345, height=38)
        self.email.pack(padx=42)
        ctk.CTkLabel(card, text="Password", anchor="w").pack(fill="x", padx=42, pady=(14, 3))
        self.password = ctk.CTkEntry(card, width=345, height=38, show="•")
        self.password.pack(padx=42)
        self.password.bind("<Return>", lambda _: self.login())
        ctk.CTkButton(card, text="Sign in", height=40, command=self.login).pack(fill="x", padx=42, pady=(28, 10))
        ctk.CTkButton(card, text="New here? Create an account", fg_color="transparent", text_color=("#3563E9", "#6C8FFF"), hover=False, command=show_register).pack(pady=(0, 42))
        self.email.focus()

    def login(self):
        ok, result = login_user(self.email.get(), self.password.get())
        if ok:
            self.on_login(result)
        else:
            messagebox.showerror("Sign in failed", result)
