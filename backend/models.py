# models.py

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import declarative_base, relationship
from ml_model import predict_image  # Importing the prediction function


Base = declarative_base()

# Color table
class Color(Base):
    __tablename__ = 'colors'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    rgb = Column(String)
    is_trans = Column(Boolean)
    num_parts = Column(Integer)
    num_sets = Column(Integer)
    y1 = Column(Integer)
    y2 = Column(Integer)

# Part category
class PartCategory(Base):
    __tablename__ = 'part_categories'
    id = Column(Integer, primary_key=True)
    name = Column(String)

# Part table
class Part(Base):
    __tablename__ = 'parts'
    part_num = Column(String, primary_key=True)
    name = Column(String)
    part_cat_id = Column(Integer, ForeignKey('part_categories.id'))
    part_material = Column(String)

    category = relationship("PartCategory")

# Element table
class Element(Base):
    __tablename__ = 'elements'
    element_id = Column(String, primary_key=True)
    part_num = Column(String, ForeignKey('parts.part_num'))
    color_id = Column(Integer, ForeignKey('colors.id'))
    design_id = Column(String, nullable=True)

    part = relationship("Part")
    color = relationship("Color")

# Uploaded but not confirmed images
class UnconfirmedImage(Base):
    __tablename__ = 'unconfirmed_images'
    id = Column(Integer, primary_key=True)
    filename = Column(String)
    upload_time = Column(String)  # ISO timestamp
    predicted_part_num = Column(Text, nullable=True) #JSON of predictions and probabilities
    predicted_color_id = Column(Text, nullable=True) #JSON of predictions and probabilities

# Confirmed and labeled images
class ConfirmedImage(Base):
    __tablename__ = 'confirmed_images'
    id = Column(Integer, primary_key=True)
    filename = Column(String)
    confirmed_part_num = Column(String, ForeignKey('parts.part_num'))
    confirmed_color_id = Column(Integer, ForeignKey('colors.id'))
    pretrained = Column(Boolean, default=False)

    part = relationship("Part")
    color = relationship("Color")
