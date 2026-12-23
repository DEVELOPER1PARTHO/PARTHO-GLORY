import random

WORDS = ["Rahi", "Nabil", "Tisha", "Sifat", "Arif", "Mim", "Rasel", "Jony",
         "Sabbir", "Nadia", "Tamim", "Rifat", "Sumaiya", "Fahim", "Ayan",
         "Priya", "Shanto", "Mehedi", "Lamia", "Rony", "Zihad", "Nusrat",
         "Sajid", "Tanha", "Imran", "Shakib", "Rupa", "Rakib", "Tanjim", "Faria"]
SUFFIX = ["", "", "", "x", "z", "7", "9"]


def make(prefix, number, style="word"):
    if style == "prefix":
        return f"{prefix}{number:03d}"
    if style == "number":
        return f"{prefix or 'Bot'}_{number:03d}"
    return f"{random.choice(WORDS)}{random.choice(SUFFIX)}{number:03d}"
