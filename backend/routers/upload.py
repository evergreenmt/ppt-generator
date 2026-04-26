import asyncio
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from services.upload_utils import validate_upload
from services.excel_parser import parse_excel
from services.slide_factory import make_slide
from services.llm_client import refine_text, fill_outline
from services.document_parser import parse_document
from services.pptx_reformatter import reformat_pptx

router = APIRouter(prefix="/api/upload", tags=["upload"])


# ── Pydantic 모델 ──────────────────────────────────────────────────────────────

class OutlineItem(BaseModel):
    order: int
    title: str
    layout_id: str
    source_text: str


class DocumentFillRequest(BaseModel):
    template_id: str
    outline: list[OutlineItem]


@router.post("/excel")
async def upload_excel(
    file: UploadFile = File(...),
    template_id: str = Form(...),
    refine_with_llm: bool = Form(False),
):
    # 1. validate_upload → bytes
    data = await validate_upload(file, allowed_exts=[".xlsx", ".csv"], max_mb=20)

    # 2. parse_excel → [{layout_id, fields, warnings}]
    try:
        parsed_rows = parse_excel(data, template_id)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "Excel 파일을 파싱할 수 없습니다. 파일 형식을 확인하세요")

    all_warnings: list[str] = []
    slides = []

    for i, row in enumerate(parsed_rows):
        all_warnings.extend(row.get("warnings", []))

        layout_id = row["layout_id"]
        fields = row["fields"]

        # 3. 각 row를 make_slide로 변환 → Slide[]
        try:
            slide = make_slide(template_id, layout_id, fields, order=i + 1)
        except HTTPException as e:
            all_warnings.append(f"행 {i + 1} 슬라이드 생성 실패: {e.detail}")
            continue

        # 4. refine_with_llm=True면 각 슬라이드 텍스트 필드에 refine_text 적용
        if refine_with_llm:
            for el in slide.elements:
                if el.type in ("text", "textarea") and el.content.strip():
                    try:
                        el.content = await refine_text(el.content)
                    except Exception as e:
                        all_warnings.append(
                            f"행 {i + 1} '{el.key}' LLM 정제 실패 (원본 유지): {str(e)}"
                        )

        slides.append(slide.model_dump())

    # 5. return {"slides": [...], "warnings": [...]}
    return {"slides": slides, "warnings": all_warnings}


# ── 기능2: Word/PDF 파이프라인 ────────────────────────────────────────────────

@router.post("/document/outline")
async def upload_document_outline(
    file: UploadFile = File(...),
    template_id: str = Form(...),
):
    """
    Word(.docx) 또는 PDF를 업로드하여 슬라이드 개요(outline)를 반환한다.
    클라이언트는 이 개요를 편집 후 /document/fill 로 전송한다.
    """
    data = await validate_upload(
        file, allowed_exts=[".docx", ".pdf"], max_mb=30
    )

    from services.upload_utils import _safe_filename
    try:
        outline = parse_document(data, _safe_filename(file.filename or ""))
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "문서를 파싱할 수 없습니다. 파일 형식을 확인하세요")

    return {"outline": outline}


@router.post("/document/fill")
async def upload_document_fill(req: DocumentFillRequest):
    """
    outline 배열을 받아 LLM으로 각 슬라이드 필드를 채운 뒤 Slide 목록을 반환한다.
    최대 5개 슬라이드를 병렬로 LLM 호출한다.
    """
    sem = asyncio.Semaphore(5)

    async def _fill_one(item: OutlineItem, order: int):
        async with sem:
            try:
                fields = await fill_outline(
                    title=item.title,
                    source_text=item.source_text,
                    layout_id=item.layout_id,
                )
            except Exception as e:
                # LLM 실패 시 타이틀만으로 기본 필드 구성
                fields = {"헤더": item.title, "본문": item.source_text[:300]}

        try:
            slide = make_slide(req.template_id, item.layout_id, fields, order=order)
            return slide.model_dump()
        except HTTPException as e:
            # 레이아웃 미존재 시 내지A 로 폴백
            slide = make_slide(req.template_id, "내지A", fields, order=order)
            return slide.model_dump()

    tasks = [_fill_one(item, i + 1) for i, item in enumerate(req.outline)]
    slides = await asyncio.gather(*tasks)

    return {"slides": list(slides)}


# ── 기능3: PPTX 재포맷 ────────────────────────────────────────────────────────

@router.post("/pptx-reformat")
async def upload_pptx_reformat(
    file: UploadFile = File(...),
    template_id: str = Form(...),
    refine_with_llm: bool = Form(False),
):
    """
    기존 .pptx 파일을 업로드하여 HS효성 레이아웃으로 재매핑된 슬라이드를 반환한다.
    refine_with_llm=True 이면 각 슬라이드의 본문을 fill_outline 으로 한 번 더 정제한다.
    """
    data = await validate_upload(
        file, allowed_exts=[".pptx"], max_mb=30
    )

    try:
        raw_slides = reformat_pptx(data, template_id)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "PPTX 파일을 처리할 수 없습니다. 파일이 손상되었거나 암호화된 경우 지원하지 않습니다")

    if not raw_slides:
        raise HTTPException(422, "슬라이드를 찾을 수 없습니다")

    sem = asyncio.Semaphore(5)

    async def _build_slide(raw: dict, order: int):
        layout_id = raw["layout_id"]
        fields = raw["fields"]

        if refine_with_llm:
            async with sem:
                title = fields.get("제목") or fields.get("헤더") or ""
                source = fields.get("본문") or fields.get("부제목") or ""
                try:
                    fields = await fill_outline(
                        title=title,
                        source_text=source,
                        layout_id=layout_id,
                    )
                except Exception:
                    pass  # 실패 시 원본 fields 유지

        try:
            slide = make_slide(template_id, layout_id, fields, order=order)
        except HTTPException:
            slide = make_slide(template_id, "내지A", fields, order=order)

        return slide.model_dump()

    tasks = [_build_slide(raw, i + 1) for i, raw in enumerate(raw_slides)]
    slides = await asyncio.gather(*tasks)

    return {"slides": list(slides)}
