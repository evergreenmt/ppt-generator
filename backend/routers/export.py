from fastapi import APIRouter
from fastapi.responses import Response
from models.slide import Presentation
from services.pptx_generator import generate_pptx

router = APIRouter(prefix="/api/export", tags=["export"])


@router.post("/pptx")
def export_pptx(presentation: Presentation):
    """Presentation JSON을 .pptx 파일로 변환하여 반환"""
    pptx_bytes = generate_pptx(presentation)
    return Response(
        content=pptx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": "attachment; filename=presentation.pptx"},
    )
