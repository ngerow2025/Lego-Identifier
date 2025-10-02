# ml_model.py

import random

def predict_image(image_path: str):
    # Fake model for now — replace with torch inference
    guesses = []
    for i in range(10):
        guesses.append({
            "part_num": f"300{i}",
            "color_id": random.randint(1, 100),
            "prob": round(random.uniform(0.05, 0.2), 3)
        })

    # Normalize probabilities
    total = sum(g["prob"] for g in guesses)
    for g in guesses:
        g["prob"] = round(g["prob"] / total, 3)

    return guesses
