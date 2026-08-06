"""Income feature operations.

The CustomTkinter UI is composed in ``dashboard.py``; this module provides a
clean feature-level import surface for future extensions.
"""
from services.finance import list_income, save_income, delete_income

__all__ = ["list_income", "save_income", "delete_income"]
