from fastapi import APIRouter, HTTPException
from services.template_registry import get_templates, get_template, get_layout

router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.get("")
def list_templates():
    return get_templates()


@router.get("/{template_id}")
def get_template_detail(template_id: str):
    tmpl = get_template(template_id)
    if not tmpl:
        raise HTTPException(404, "템플릿을 찾을 수 없습니다")
    return tmpl


@router.get("/{template_id}/layouts/{layout_id}")
def get_layout_detail(template_id: str, layout_id: str):
    layout = get_layout(template_id, layout_id)
    if not layout:
        raise HTTPException(404, "레이아웃을 찾을 수 없습니다")
    return layout
