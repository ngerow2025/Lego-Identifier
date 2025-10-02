# db.py

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

from models import Base, Color, Part, PartCategory, Part, Element, ConfirmedImage

DATABASE_URL = "sqlite:///./lego.db"
PRETRAINED_IMAGE_DIR = "static/pretrain"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine) 

def load_csv_data():
    session = SessionLocal()

    # Load colors
    colors = pd.read_csv("data/colors.csv")
    for _, row in colors.iterrows():
        session.merge(Color(
            id=row["id"],
            name=row["name"],
            rgb=row["rgb"],
            is_trans=row["is_trans"] in ["True", "true", True, 1],
            num_parts=row["num_parts"],
            num_sets=row["num_sets"],
            y1=row["y1"],
            y2=row["y2"]
        ))

    # Load part categories
    categories = pd.read_csv("data/part_categories.csv")
    for _, row in categories.iterrows():
        session.merge(PartCategory(
            id=row["id"],
            name=row["name"]
        ))

    # Load parts
    parts = pd.read_csv("data/parts.csv")
    for _, row in parts.iterrows():
        session.merge(Part(
            part_num=row["part_num"],
            name=row["name"],
            part_cat_id=row["part_cat_id"],
            part_material=row["part_material"]
        ))

    # Load elements
    elements = pd.read_csv("data/elements.csv")
    for _, row in elements.iterrows():
        session.merge(Element(
            element_id=row["element_id"],
            part_num=row["part_num"],
            color_id=row["color_id"],
            design_id=row.get("design_id", None)
        ))

    session.commit()
    session.close()


def import_pretrained_images():
    session = SessionLocal()

    # Track existing confirmed image filenames to avoid duplicates
    existing_files = {
        img.filename for img in session.query(ConfirmedImage).all()
    }

    for fname in os.listdir(PRETRAINED_IMAGE_DIR):
        if not fname.endswith(".jpg"):
            continue

        parts = fname.replace(".jpg", "").split("_")
        if len(parts) != 2:
            print(f"Skipping malformed filename: {fname}")
            continue

        part_num, color_id_str = parts
        try:
            color_id = int(color_id_str)
        except ValueError:
            print(f"Invalid color_id in filename: {fname}")
            continue

        # Validate part and color
        part = session.query(Part).filter(Part.part_num == part_num).first()
        color = session.query(Color).filter(Color.id == color_id).first()

        if not part or not color:
            print(f"Invalid part/color for file: {fname}")
            continue

        if fname in existing_files:
            continue  # Avoid duplicates

        confirmed = ConfirmedImage(
            filename=fname,
            confirmed_part_num=part.part_num,
            confirmed_color_id=color.id
        )
        session.add(confirmed)

    session.commit()
    session.close()
