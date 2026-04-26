"""
pptx_reformatter.py – 기존 .pptx 파일에서 텍스트를 추출하여
HS효성 레이아웃으로 재매핑한다.

반환 형식:
    [{"layout_id": str, "fields": {key: value}}, ...]
"""

import io
from pptx import Presentation as PptxPrs


def _extract_slide_texts(slide) -> list[str]:
    """
    슬라이드에서 텍스트 블록 목록을 반환한다.
    placeholder 있는 도형 우선, 없으면 has_text_frame=True & len(text.strip())>3 도형.
    """
    texts: list[str] = []

    # 1. placeholder 도형 우선 (placeholder_format은 비 placeholder 도형에서 예외 발생)
    ph_texts: list[str] = []
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        try:
            ph_fmt = shape.placeholder_format
        except (ValueError, AttributeError):
            ph_fmt = None
        if ph_fmt is not None:
            text = shape.text_frame.text.strip()
            if text:
                ph_texts.append(text)

    if ph_texts:
        return ph_texts

    # 2. 텍스트 프레임이 있는 일반 도형
    for shape in slide.shapes:
        if shape.has_text_frame:
            text = shape.text_frame.text.strip()
            if len(text) > 3:
                texts.append(text)

    return texts


def _classify_layout(slide_index: int, texts: list[str]) -> tuple[str, dict]:
    """
    텍스트 블록 패턴으로 레이아웃과 필드를 추정한다.

    Returns
    -------
    (layout_id, fields)
    """
    if not texts:
        return "내지A", {"헤더": "", "본문": ""}

    # 블록 없음 → 내지A 빈 필드
    if len(texts) == 0:
        return "내지A", {"헤더": "", "본문": ""}

    # 텍스트 블록 1개 & 짧음(<30자) → 장페이지A (제목만)
    if len(texts) == 1 and len(texts[0]) < 30:
        return "장페이지A", {"제목": texts[0], "장번호": ""}

    # 첫 슬라이드: 표지A 강제 시도 (후처리에서 덮어씀)
    if slide_index == 0:
        # 첫 슬라이드는 reformat_pptx 에서 표지A로 강제
        title = texts[0]
        subtitle = texts[1] if len(texts) > 1 else ""
        return "표지A", {"제목": title, "부제목": subtitle, "팀명": "", "날짜": ""}

    # 블록 1~2개 → 내지A
    header = texts[0]
    body = "\n".join(texts[1:])[:800] if len(texts) > 1 else ""
    return "내지A", {"헤더": header, "본문": body}


def reformat_pptx(data: bytes, template_id: str) -> list[dict]:
    """
    기존 .pptx bytes를 읽어 각 슬라이드를 HS효성 레이아웃으로 재매핑한다.

    Parameters
    ----------
    data : bytes
        업로드된 .pptx 파일의 raw bytes
    template_id : str
        대상 HS효성 템플릿 ID (현재는 참조용)

    Returns
    -------
    list[dict]
        [{"layout_id": str, "fields": {key: value}}, ...]
    """
    prs = PptxPrs(io.BytesIO(data))
    result: list[dict] = []

    for i, slide in enumerate(prs.slides):
        texts = _extract_slide_texts(slide)
        layout_id, fields = _classify_layout(i, texts)

        # 첫 슬라이드: 표지A 강제 적용 (분류기가 다른 결과를 낸 경우도 덮어씀)
        if i == 0 and layout_id != "표지A":
            title = texts[0] if texts else ""
            subtitle = texts[1] if len(texts) > 1 else ""
            layout_id = "표지A"
            fields = {"제목": title, "부제목": subtitle, "팀명": "", "날짜": ""}

        result.append({"layout_id": layout_id, "fields": fields})

    return result
