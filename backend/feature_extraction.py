"""Feature extraction - identical to the function used in the training notebook.
The same function must be used for training and for prediction."""
import string


def extract_features(password: str) -> dict:
    return {
        "length": len(password),
        "uppercase_count": sum(c.isupper() for c in password),
        "lowercase_count": sum(c.islower() for c in password),
        "digit_count": sum(c.isdigit() for c in password),
        "special_count": sum(c in string.punctuation for c in password),
    }


def get_suggestions(password: str, features: dict) -> list:
    """Human-readable tips to improve the password."""
    tips = []
    if features["length"] < 12:
        tips.append(f"Use at least 12 characters (currently {features['length']}).")
    if features["uppercase_count"] == 0:
        tips.append("Add uppercase letters (A-Z).")
    if features["lowercase_count"] == 0:
        tips.append("Add lowercase letters (a-z).")
    if features["digit_count"] == 0:
        tips.append("Add numbers (0-9).")
    if features["special_count"] == 0:
        tips.append("Add special characters like ! @ # $ %.")
    if password and len(set(password)) <= len(password) // 2:
        tips.append("Avoid repeating the same characters too often.")
    return tips