"""Application configuration.

Database values can be overridden through environment variables so credentials do
not need to be committed to source control.
"""
import os

APP_NAME = "Expense Tracker"
WINDOW_WIDTH = 1240
WINDOW_HEIGHT = 760

DB_CONFIG = {
    "host": os.getenv("EXPENSE_DB_HOST", "localhost"),
    "user": os.getenv("EXPENSE_DB_USER", "root"),
    "password": os.getenv("EXPENSE_DB_PASSWORD", "root"),
    "database": os.getenv("EXPENSE_DB_NAME", "expense_tracker"),
    "port": int(os.getenv("EXPENSE_DB_PORT", "3306")),
}

PRIMARY_COLOR = "#3563E9"
SECONDARY_COLOR = "#14213D"
BACKGROUND_COLOR = "#F5F7FB"
SUCCESS_COLOR = "#1FAD70"
ERROR_COLOR = "#E04F5F"
TEXT_COLOR = "#1D2939"

EXPENSE_CATEGORIES = [
    "Food", "Shopping", "Travel", "Bills", "Entertainment", "Medical",
    "Education", "Investment", "Others",
]
PAYMENT_MODES = ["Cash", "Card", "UPI", "Bank Transfer", "Other"]
