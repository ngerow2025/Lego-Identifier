# routes/api.py (continuation)

from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from db import SessionLocal
from models import UnconfirmedImage, ConfirmedImage, Part, Color
from typing import List, Dict
import os

# Simulated model prediction
from ml_model import predict_image  # implement below

router = APIRouter()

import json

@router.post("/predict")
async def predict_images(image_ids: List[int]):
    session = SessionLocal()
    results = []
    combined_scores_part = {}
    combined_scores_color = {}

    for img_id in image_ids:
        img = session.query(UnconfirmedImage).filter(UnconfirmedImage.id == img_id).first()
        if not img:
            raise HTTPException(status_code=404, detail=f"Image {img_id} not found")

        part_guesses = []
        color_guesses = []

        if img.predicted_part_num and img.predicted_color_id:
            # Load from cache
            part_guesses = json.loads(img.predicted_part_num)
            color_guesses = json.loads(img.predicted_color_id)
        else:
            # Run model prediction
            image_path = os.path.join("uploads", img.filename)
            part_guesses, color_guesses = predict_image(image_path)

            # Cache in DB
            img.predicted_part_num = json.dumps(part_guesses)
            img.predicted_color_id = json.dumps(color_guesses)
            session.add(img)

        # Add to combined part scores
        for guess in part_guesses:
            pid = guess["id"]
            combined_scores_part[pid] = combined_scores_part.get(pid, 0) + guess["prob"]

        # Add to combined color scores
        for guess in color_guesses:
            cid = str(guess["id"])
            combined_scores_color[cid] = combined_scores_color.get(cid, 0) + guess["prob"]

        # For per-image result
        results.append({
            "image_id": img.id,
            "part_guesses": part_guesses,
            "color_guesses": color_guesses
        })

    session.commit()
    session.close()

    # Sort combined results
    sorted_part = sorted(combined_scores_part.items(), key=lambda x: -x[1])
    sorted_color = sorted(combined_scores_color.items(), key=lambda x: -x[1])

    return {
        "individual_predictions": results,
        "combined_prediction": {
            "part_num": [
                { "id": pid, "prob": round(prob, 4) }
                for pid, prob in sorted_part[:10]
            ],
            "color_id": [
                { "id": cid, "prob": round(prob, 4) }
                for cid, prob in sorted_color[:10]
            ]
        }
    }



@router.post("/confirm")
async def confirm_images(confirmations: List[Dict]):
    """
    Confirm a list of unconfirmed image predictions by providing the correct part_num and color_id.
    Example input:
    [
        {"id": 1, "part_num": "3001", "color_id": 1},
        {"id": 2, "part_num": "3002", "color_id": 5}
    ]
    """
    session = SessionLocal()
    confirmed_ids = []

    for entry in confirmations:
        img_id = entry.get("id")
        part_num = entry.get("part_num")
        color_id = entry.get("color_id")

        if not img_id or not part_num or color_id is None:
            raise HTTPException(status_code=400, detail="Missing id, part_num, or color_id")

        # Get unconfirmed image
        img = session.query(UnconfirmedImage).filter(UnconfirmedImage.id == img_id).first()
        if not img:
            raise HTTPException(status_code=404, detail=f"Image ID {img_id} not found")

        # Create confirmed image record
        confirmed = ConfirmedImage(
            filename=img.filename,
            confirmed_part_num=part_num,
            confirmed_color_id=color_id
        )
        session.add(confirmed)
        session.delete(img)
        confirmed_ids.append(img.id)

    session.commit()
    session.close()

    return {"confirmed_ids": confirmed_ids}
