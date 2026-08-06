"""Authentication and account validation."""
import re
import bcrypt
from database import database_cursor

EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"


def validate_email(email):
    return re.match(EMAIL_PATTERN, email.strip()) is not None


def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password, hashed_password):
    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))


def register_user(full_name, email, password):
    full_name, email = full_name.strip(), email.strip().lower()
    if len(full_name) < 3:
        return False, "Name must contain at least 3 characters."
    if not validate_email(email):
        return False, "Enter a valid email address."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    try:
        with database_cursor() as (_, cursor):
            cursor.execute("SELECT user_id FROM users WHERE email=%s", (email,))
            if cursor.fetchone():
                return False, "An account already exists for this email."
            cursor.execute(
                "INSERT INTO users(full_name, email, password) VALUES(%s, %s, %s)",
                (full_name, email, hash_password(password)),
            )
        return True, "Your account is ready. Please sign in."
    except Exception as exc:
        return False, f"Could not create account: {exc}"


def login_user(email, password):
    try:
        with database_cursor() as (_, cursor):
            cursor.execute("SELECT user_id, full_name, password FROM users WHERE email=%s", (email.strip().lower(),))
            user = cursor.fetchone()
        if not user or not verify_password(password, user[2]):
            return False, "Invalid email or password."
        return True, {"user_id": user[0], "full_name": user[1], "email": email.strip().lower()}
    except Exception as exc:
        return False, f"Could not sign in: {exc}"
