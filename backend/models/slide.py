from pydantic import BaseModel
from typing import Any


class SlideElement(BaseModel):
    id: str
    type: str  # text | textarea | bullets | image
    key: str
    label: str
    content: str = ""
    fontSize: int = 18
    bold: bool = False
    color: str = "#323232"
    x: float = 0      # % of slide width
    y: float = 0      # % of slide height
    w: float = 100
    h: float = 10


class Slide(BaseModel):
    id: str
    layout_id: str
    layout_name: str
    order: int
    elements: list[SlideElement] = []


class Presentation(BaseModel):
    template_id: str
    slides: list[Slide] = []


class GenerateRequest(BaseModel):
    raw_text: str
    max_slides: int = 10
    style: str = "보고서"


class RefineRequest(BaseModel):
    content: str
    context: str = ""
