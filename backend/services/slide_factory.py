import uuid
from fastapi import HTTPException
from models.slide import Slide, SlideElement
from services.template_registry import get_layout


def make_slide(template_id: str, layout_id: str, fields: dict, order: int) -> Slide:
    layout = get_layout(template_id, layout_id)
    if not layout:
        raise HTTPException(400, f"레이아웃 {layout_id}을 찾을 수 없습니다")

    elements = []
    for ph in layout["placeholders"]:
        preview_el = next(
            (e for e in layout["preview"]["elements"] if e["key"] == ph["key"]), {}
        )
        elements.append(
            SlideElement(
                id=f"el-{uuid.uuid4().hex[:8]}",
                type=ph["type"],
                key=ph["key"],
                label=ph["label"],
                content=fields.get(ph["key"], ""),
                fontSize=ph.get("fontSize", 18),
                bold=ph.get("bold", False),
                color=preview_el.get("color", "#323232"),
                x=preview_el.get("x", 0),
                y=preview_el.get("y", 0),
                w=preview_el.get("w", 90),
                h=preview_el.get("h", 10),
            )
        )

    return Slide(
        id=f"slide-{uuid.uuid4().hex[:8]}",
        layout_id=layout_id,
        layout_name=layout["name"],
        order=order,
        elements=elements,
    )
