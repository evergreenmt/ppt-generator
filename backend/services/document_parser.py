"""
document_parser.py – Word(.docx) 및 PDF 텍스트 추출 후 슬라이드 개요 분할.

반환 형식:
    [
        {
            "order": int,
            "title": str,
            "suggested_layout_id": str,
            "source_text": str,     # 해당 섹션 본문 최대 800자
        },
        ...
    ]
"""

import io
from pathlib import Path
from fastapi import HTTPException


# ── Word 처리 ──────────────────────────────────────────────────────────────────

def _parse_word(data: bytes) -> list[dict]:
    from docx import Document

    doc = Document(io.BytesIO(data))
    paragraphs = list(doc.paragraphs)

    sections: list[dict] = []
    current_title: str | None = None
    current_layout: str = "내지A"
    body_lines: list[str] = []
    heading1_count: int = 0

    def _flush(title: str, layout: str, lines: list[str], order: int) -> dict:
        text = "\n".join(lines).strip()[:800]
        return {
            "order": order,
            "title": title,
            "suggested_layout_id": layout,
            "source_text": text,
        }

    def _is_heuristic_heading(para) -> bool:
        """bold=True && 텍스트 길이 < 50 이면 헤딩으로 간주"""
        text = para.text.strip()
        if not text or len(text) >= 50:
            return False
        return any(run.bold for run in para.runs)

    has_headings = any(
        p.style.name.startswith("Heading") for p in paragraphs
    )

    for para in paragraphs:
        text = para.text.strip()
        style = para.style.name

        is_h1 = style == "Heading 1"
        is_h2 = style == "Heading 2"
        is_heuristic = (not has_headings) and _is_heuristic_heading(para)

        if is_h1 or (is_heuristic and has_headings is False):
            # H1: 첫 번째는 표지A, 이후는 장페이지A
            if current_title is not None:
                sections.append(_flush(current_title, current_layout, body_lines, len(sections) + 1))
            heading1_count += 1
            current_title = text
            current_layout = "표지A" if heading1_count == 1 else "장페이지A"
            body_lines = []

        elif is_h2:
            if current_title is not None:
                sections.append(_flush(current_title, current_layout, body_lines, len(sections) + 1))
            current_title = text
            current_layout = "내지A"
            body_lines = []

        elif is_heuristic:
            # 휴리스틱 모드 (헤딩 스타일 없는 문서)
            if current_title is not None:
                sections.append(_flush(current_title, current_layout, body_lines, len(sections) + 1))
            heading1_count += 1
            current_title = text
            current_layout = "표지A" if heading1_count == 1 else "내지A"
            body_lines = []

        else:
            if text:
                body_lines.append(text)

    # 마지막 섹션 flush
    if current_title is not None:
        sections.append(_flush(current_title, current_layout, body_lines, len(sections) + 1))

    # 헤딩/휴리스틱 모두 없는 평문 문서: 800자 단위로 분할
    if not sections:
        full_text = "\n".join(p.text.strip() for p in paragraphs if p.text.strip())
        if not full_text:
            raise HTTPException(422, "텍스트를 추출할 수 없습니다")
        chunks = [full_text[i:i + 800] for i in range(0, len(full_text), 800)]
        for idx, chunk in enumerate(chunks):
            first_line = chunk.splitlines()[0][:60] if chunk.splitlines() else f"슬라이드 {idx + 1}"
            sections.append({
                "order": idx + 1,
                "title": first_line,
                "suggested_layout_id": "표지A" if idx == 0 else "내지A",
                "source_text": chunk,
            })

    return sections


# ── PDF 처리 ──────────────────────────────────────────────────────────────────

def _flatten_outline(outline_items: list, reader) -> list[tuple[str, int]]:
    """pypdf outline을 (title, page_number) 목록으로 평탄화 (재귀)."""
    result = []
    for item in outline_items:
        if isinstance(item, list):
            result.extend(_flatten_outline(item, reader))
        else:
            try:
                title = item.get("/Title", "") if hasattr(item, "get") else str(item)
                page_num = reader.get_destination_page_number(item)
                result.append((title, page_num))
            except Exception:
                pass
    return result


def _parse_pdf(data: bytes) -> list[dict]:
    import pdfplumber
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    outline = reader.outline

    sections: list[dict] = []

    # ── 방법 1: 북마크(outline) 기반 ──
    if outline:
        flat = _flatten_outline(outline, reader)
        flat.sort(key=lambda x: x[1])  # 페이지 번호 순 정렬

        with pdfplumber.open(io.BytesIO(data)) as pdf:
            total_pages = len(pdf.pages)

            for i, (title, start_page) in enumerate(flat):
                end_page = flat[i + 1][1] if i + 1 < len(flat) else total_pages

                body_parts = []
                for pg_idx in range(start_page, min(end_page, total_pages)):
                    try:
                        pg_text = pdf.pages[pg_idx].extract_text() or ""
                        body_parts.append(pg_text)
                    except Exception:
                        pass

                body = "\n".join(body_parts).strip()[:800]
                layout = "표지A" if i == 0 else ("장페이지A" if i % 5 == 0 else "내지A")
                sections.append({
                    "order": i + 1,
                    "title": title,
                    "suggested_layout_id": layout,
                    "source_text": body,
                })

        if sections:
            return sections

    # ── 방법 2: 페이지 1장 = 슬라이드 1장, 첫 줄 = 제목 ──
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        all_empty = True
        for i, page in enumerate(pdf.pages):
            try:
                text = page.extract_text() or ""
            except Exception:
                text = ""

            if text.strip():
                all_empty = False

            lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
            title = lines[0][:60] if lines else f"슬라이드 {i + 1}"
            body = "\n".join(lines[1:]).strip()[:800] if len(lines) > 1 else ""

            layout = "표지A" if i == 0 else "내지A"
            sections.append({
                "order": i + 1,
                "title": title,
                "suggested_layout_id": layout,
                "source_text": body,
            })

        if all_empty:
            raise HTTPException(422, "텍스트를 추출할 수 없습니다")

    return sections


# ── 공개 API ──────────────────────────────────────────────────────────────────

def parse_document(data: bytes, filename: str) -> list[dict]:
    """
    Word(.docx) 또는 PDF 파일에서 슬라이드 개요를 추출한다.

    Parameters
    ----------
    data : bytes
        업로드된 파일의 raw bytes
    filename : str
        원본 파일명 (확장자로 형식 판별)

    Returns
    -------
    list[dict]
        각 항목: {"order", "title", "suggested_layout_id", "source_text"}

    Raises
    ------
    HTTPException(422)
        스캔 PDF 등 텍스트를 추출할 수 없는 경우
    HTTPException(400)
        지원하지 않는 파일 형식
    """
    ext = Path(filename).suffix.lower()

    if ext == ".docx":
        return _parse_word(data)
    elif ext == ".pdf":
        return _parse_pdf(data)
    else:
        raise HTTPException(400, f"지원하지 않는 파일 형식: {ext}. 허용: .docx, .pdf")
