import re
import sys
import getpass
from typing import Optional

COMMON_PASSWORDS = {
    "password", "123456", "123456789", "qwerty", "abc123", "password1",
    "111111", "12345678", "letmein", "iloveyou", "admin", "welcome",
    "monkey", "login", "starwars", "dragon", "football", "123123",
    "qwertyuiop", "1q2w3e4r", "sunshine", "princess", "passw0rd",
}


def check_length(password: str) -> "tuple[int, Optional[str]]":
    length = len(password)
    if length < 8:
        return 0, "Too short — use at least 8 characters (12+ is better)."
    elif length < 12:
        return 1, "Decent length, but 12+ characters is stronger."
    elif length < 16:
        return 2, None
    else:
        return 3, None


def check_character_variety(password: str) -> "tuple[int, list[str]]":
    feedback = []
    score = 0

    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"\d", password))
    has_special = bool(re.search(r"[^a-zA-Z0-9]", password))

    if has_lower:
        score += 1
    else:
        feedback.append("Add lowercase letters.")

    if has_upper:
        score += 1
    else:
        feedback.append("Add uppercase letters.")

    if has_digit:
        score += 1
    else:
        feedback.append("Add numbers.")

    if has_special:
        score += 1
    else:
        feedback.append("Add special characters (e.g. ! @ # $ % ^ & *).")

    return score, feedback


def check_repeats_and_sequences(password: str) -> "tuple[int, list[str]]":
    feedback = []
    penalty = 0

    if re.search(r"(.)\1\1", password):
        penalty += 1
        feedback.append("Avoid repeating the same character 3+ times in a row.")

    sequences = ["0123456789", "abcdefghijklmnopqrstuvwxyz", "qwertyuiop", "asdfghjkl", "zxcvbnm"]
    lowered = password.lower()
    found_sequence = False
    for seq in sequences:
        for i in range(len(seq) - 3):
            chunk = seq[i:i + 4]
            if chunk in lowered or chunk[::-1] in lowered:
                found_sequence = True
                break
        if found_sequence:
            break
    if found_sequence:
        penalty += 1
        feedback.append("Avoid predictable sequences (e.g. '1234', 'abcd', 'qwerty').")

    return penalty, feedback


def check_common_password(password: str) -> bool:
    return password.lower() in COMMON_PASSWORDS


def assess_password(password: str) -> dict:
    if not password:
        return {
            "score": 0,
            "max_score": 10,
            "rating": "Invalid",
            "feedback": ["Password cannot be empty."],
        }

    feedback = []

    length_score, length_feedback = check_length(password)
    if length_feedback:
        feedback.append(length_feedback)

    variety_score, variety_feedback = check_character_variety(password)
    feedback.extend(variety_feedback)

    penalty, penalty_feedback = check_repeats_and_sequences(password)
    feedback.extend(penalty_feedback)

    is_common = check_common_password(password)
    if is_common:
        feedback.append("This is one of the most commonly used passwords — choose something unique.")

    raw_score = length_score + variety_score - penalty
    if is_common:
        raw_score = 0

    max_score = 7
    score = max(0, min(raw_score, max_score))

    rating = rate_password(score, max_score, is_common)

    if not feedback:
        feedback.append("Strong password — no obvious weaknesses detected.")

    return {
        "score": score,
        "max_score": max_score,
        "rating": rating,
        "feedback": feedback,
    }


def rate_password(score: int, max_score: int, is_common: bool) -> str:
    if is_common:
        return "Very Weak"
    ratio = score / max_score
    if ratio < 0.3:
        return "Very Weak"
    elif ratio < 0.5:
        return "Weak"
    elif ratio < 0.7:
        return "Moderate"
    elif ratio < 0.9:
        return "Strong"
    else:
        return "Very Strong"


def print_bar(score: int, max_score: int) -> str:
    filled = round((score / max_score) * 20)
    return "[" + "#" * filled + "-" * (20 - filled) + f"]  {score}/{max_score}"


def print_report(password: str, result: dict) -> None:
    print("\n" + "=" * 50)
    print("PASSWORD STRENGTH REPORT")
    print("=" * 50)
    print(f"Rating: {result['rating']}")
    print(print_bar(result['score'], result['max_score']))
    print("\nFeedback:")
    for line in result["feedback"]:
        print(f"  - {line}")
    print("=" * 50 + "\n")


def main():
    if len(sys.argv) > 1:
        password = sys.argv[1]
    else:
        try:
            password = getpass.getpass("Enter a password to check (input hidden): ")
        except Exception:
            password = input("Enter a password to check: ")

    result = assess_password(password)
    print_report(password, result)


if __name__ == "__main__":
    main()
