from fastapi import APIRouter, HTTPException
from models.slide import GenerateRequest, RefineRequest
from services.llm_client import refine_text, structure_content
from services.slide_factory import make_slide

router = APIRouter(prefix="/api/generate", tags=["generate"])

LAYOUT_FIELD_MAP = {
    "cover_a": ["부문명", "제목", "부제목", "날짜"],
    "chapter_a": ["장번호", "장제목"],
    "content_a": ["헤더제목", "본문내용"],
    "content_b": ["헤더제목", "항목1", "항목2", "항목3", "항목4", "항목5"],
}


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
        slides.append(make_slide("HS효성", layout_id, fields, i + 1))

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
    slide = make_slide(template_id, layout_id, {}, order)
    return slide.model_dump()
