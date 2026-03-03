import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def cargar_high_score():
    try:
        with open(os.path.join(BASE_DIR, "highscore.txt"), "r") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0

def guardar_high_score(score):
    with open(os.path.join(BASE_DIR, "highscore.txt"), "w") as f:
        f.write(str(score))
