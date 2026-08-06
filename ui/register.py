"""Registration view used by the main application."""
import customtkinter as ctk
from tkinter import messagebox
from auth import register_user


class RegisterFrame(ctk.CTkFrame):
    def __init__(self, master, show_login):
        super().__init__(master, fg_color="transparent")
        self.show_login = show_login
        card = ctk.CTkFrame(self, width=430, corner_radius=18)
        card.pack(expand=True)
        ctk.CTkLabel(card, text="Create your account", font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(38, 5))
        ctk.CTkLabel(card, text="Start making every rupee count.", text_color="gray").pack(pady=(0, 22))
        self.entries = {}
        for key, label, secret in [("name", "Full name", False), ("email", "Email address", False), ("password", "Password (8+ characters)", True), ("confirm", "Confirm password", True)]:
            ctk.CTkLabel(card, text=label, anchor="w").pack(fill="x", padx=42, pady=(8, 3))
            entry = ctk.CTkEntry(card, width=345, height=38, show="•" if secret else "")
            entry.pack(padx=42)
            self.entries[key] = entry
        ctk.CTkButton(card, text="Create account", height=40, command=self.register).pack(fill="x", padx=42, pady=(26, 10))
        ctk.CTkButton(card, text="Already have an account? Sign in", fg_color="transparent", text_color=("#3563E9", "#6C8FFF"), hover=False, command=show_login).pack(pady=(0, 32))

    def register(self):
        if self.entries["password"].get() != self.entries["confirm"].get():
            messagebox.showerror("Password mismatch", "The passwords do not match.")
            return
        ok, result = register_user(self.entries["name"].get(), self.entries["email"].get(), self.entries["password"].get())
        if ok:
            messagebox.showinfo("Account created", result)
            self.show_login()
        else:
            messagebox.showerror("Registration failed", result)
