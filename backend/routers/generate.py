import uuid
from fastapi import APIRouter, HTTPException
from models.slide import GenerateRequest, RefineRequest, Slide, SlideElement
from services.llm_client import refine_text, structure_content
from services.template_registry import get_layout

router = APIRouter(prefix="/api/generate", tags=["generate"])

LAYOUT_FIELD_MAP = {
    "cover_a": ["부문명", "제목", "부제목", "날짜"],
    "chapter_a": ["장번호", "장제목"],
    "content_a": ["헤더제목", "본문내용"],
    "content_b": ["헤더제목", "항목1", "항목2", "항목3", "항목4", "항목5"],
}


def _make_slide(template_id: str, layout_id: str, fields: dict, order: int) -> Slide:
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


@router.post("/structure")
async def generate_structure(req: GenerateRequest):
    """원본 텍스트를 LLM으로 슬라이드 JSON 구조로 변환"""
    try:
        result = await structure_content(req.raw_text, req.max_slides)
    except Exception as e:
        raise HTTPException(500, f"LLM 오류: {str(e)}")

    slides = []
    for i, slide_data in enumerate(result.get("slides", [])):
        layout_id = slide_data.get("layout_id", "내지A")
        fields = slide_data.get("fields", {})
        slides.append(_make_slide("HS효성", layout_id, fields, i + 1))

    return {"slides": [s.model_dump() for s in slides]}


@router.post("/refine")
async def refine_element(req: RefineRequest):
    """개별 텍스트를 보고서 문체로 다듬기"""
    try:
        refined = await refine_text(req.content, req.context)
        return {"content": refined}
    except Exception as e:
        raise HTTPException(500, f"LLM 오류: {str(e)}")


@router.post("/blank-slide")
def create_blank_slide(template_id: str, layout_id: str, order: int = 1):
    """빈 슬라이드 생성 (레이아웃 선택 후 수동 추가)"""
    slide = _make_slide(template_id, layout_id, {}, order)
    return slide.model_dump()
