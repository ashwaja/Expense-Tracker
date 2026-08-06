from datetime import datetime


def parse_amount(value):
    try:
        amount = float(str(value).strip())
    except ValueError as exc:
        raise ValueError("Amount must be a number.") from exc
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return round(amount, 2)


def parse_date(value):
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("Use date format YYYY-MM-DD.") from exc


def money(value):
    return f"₹{float(value):,.2f}"
