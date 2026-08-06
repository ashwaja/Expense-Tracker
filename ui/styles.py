from tkinter import ttk


def apply_theme(root):
    style = ttk.Style(root)

    style.theme_use("clam")

    style.configure(
        "Title.TLabel",
        font=("Segoe UI", 22, "bold")
    )

    style.configure(
        "Heading.TLabel",
        font=("Segoe UI", 12, "bold")
    )

    style.configure(
        "Body.TLabel",
        font=("Segoe UI", 10)
    )

    style.configure(
        "TButton",
        font=("Segoe UI", 11),
        padding=8
    )

    style.configure(
        "TEntry",
        padding=5
    )