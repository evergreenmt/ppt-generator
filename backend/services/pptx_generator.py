import io
from pathlib import Path
from pptx import Presentation as PptxPrs
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from models.slide import Presentation

TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "hyosung_template.pptx"

# layout_id → HS효성 레이아웃 이름 매핑
LAYOUT_NAME_MAP = {
    "표지A": "HS효성_표지A",
    "표지B": "HS효성_표지B",
    "표지C": "HS효성_표지C",
    "표지D": "HS효성_표지D",
    "장페이지A": "HS효성_장페이지A",
    "장페이지B": "HS효성_장페이지B",
    "장페이지C": "HS효성_장페이지C",
    "장페이지D": "HS효성_장페이지D",
    "목차_가로형": "HS효성_목차_가로형",
    "목차_세로형": "HS효성_목차_세로형",
    "내지A": "HS효성_내지A",
    "내지B": "HS효성_내지B",
    "인포그래픽A": "HS효성_인포스래픽A",
    "인포그래픽B": "HS효성_인포스래픽B",
    "항목구분표_나눔형": "HS효성_항목구분표_나눔형",
    "항목구분표_가로활용형": "HS효성_항목구분표_가로활용형",
    "항목구분표_순환형A": "HS효성_항목구분표_순환형A",
    "항목구분표_순환형B": "HS효성_항목구분표_순환형B",
    "이벤트A": "HS효성_이벤트성 페이지A",
    "이벤트B": "HS효성_이벤트성 페이지B",
    "이벤트C": "HS효성_이벤트성 페이지C",
    "이벤트D": "HS효성_이벤트성 페이지D",
}

# layout_id → { field_key: placeholder_idx }
PLACEHOLDER_MAP = {
    "표지A":    {"제목": 0, "부제목": 14, "팀명": 11, "날짜": 15},
    "표지B":    {"제목": 0, "부제목": 14, "팀명": 11, "날짜": 15},
    "표지C":    {"제목": 0, "부제목": 14, "팀명": 11, "날짜": 15},
    "표지D":    {"제목": 0, "부제목": 14, "팀명": 11, "날짜": 15},
    "장페이지A": {"제목": 0, "장번호": 16},
    "장페이지B": {"제목": 0, "장번호": 16},
    "장페이지C": {"제목": 0, "장번호": 17},
    "장페이지D": {"제목": 0, "장번호": 17},
    "내지A":    {"헤더": 26, "본문": 27},
    "내지B":    {"헤더": 26, "본문": 27},
    "인포그래픽A": {"헤더": 26, "본문": 27},
    "인포그래픽B": {"헤더": 26, "본문": 27},
    "항목구분표_나눔형": {"헤더": 26, "본문": 27},
    "항목구분표_가로활용형": {"헤더": 26, "본문": 27},
    "항목구분표_순환형A": {"헤더": 26, "본문": 27},
    "항목구분표_순환형B": {"헤더": 26, "본문": 27},
    "이벤트A": {"제목": 0, "소제목": 10, "항목1": 24, "항목2": 25, "본문": 28},
    "이벤트B": {"제목": 0, "소제목": 10, "항목1": 24, "항목2": 25, "본문": 28},
    "이벤트C": {"본문": 12, "소제목": 11, "강조": 10},
    "이벤트D": {"제목": 13, "부제목": 12, "날짜": 11},
    "목차_가로형": {"제목": 23, "장1번호": 10, "장1제목": 11, "장1내용": 12,
                   "장2번호": 13, "장2제목": 14, "장2내용": 15,
                   "장3번호": 16, "장3제목": 17, "장3내용": 18,
                   "장4번호": 19, "장4제목": 20, "장4내용": 21},
    "목차_세로형": {"제목": 23, "장1번호": 42, "장1제목": 29, "장1내용": 30,
                   "장2번호": 32, "장2제목": 33, "장2내용": 34,
                   "장3번호": 44, "장3제목": 37, "장3내용": 38,
                   "장4번호": 43, "장4제목": 39, "장4내용": 40},
}


def _delete_all_slides(prs: PptxPrs) -> None:
    sldIdLst = prs.slides._sldIdLst
    for sId in list(sldIdLst):
        rId = sId.get(
            "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        )
        if rId:
            try:
                prs.part.drop_rel(rId)
            except Exception:
                pass
        sldIdLst.remove(sId)


def _fill_ph(slide, idx: int, text: str, font_size: int | None = None) -> None:
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            try:
                tf = ph.text_frame
                tf.clear()
                # 멀티라인 처리
                lines = text.split("\n")
                for i, line in enumerate(lines):
                    if i == 0:
                        p = tf.paragraphs[0]
                    else:
                        p = tf.add_paragraph()
                    p.text = line
                    if font_size and p.runs:
                        p.runs[0].font.size = Pt(font_size)
            except Exception:
                try:
                    ph.text = text
                except Exception:
                    pass
            break


def _fill_placeholders(slide, fields: dict, layout_id: str) -> None:
    ph_map = PLACEHOLDER_MAP.get(layout_id, {})
    for field_key, idx in ph_map.items():
        content = fields.get(field_key, "")
        if content:
            _fill_ph(slide, idx, content)


def generate_pptx(presentation: Presentation) -> bytes:
    prs = PptxPrs(str(TEMPLATE_PATH))
    layout_map = {l.name: l for l in prs.slide_master.slide_layouts}

    _delete_all_slides(prs)

    for slide_data in sorted(presentation.slides, key=lambda s: s.order):
        layout_name = LAYOUT_NAME_MAP.get(slide_data.layout_id)
        if not layout_name or layout_name not in layout_map:
            continue
        layout = layout_map[layout_name]
        slide = prs.slides.add_slide(layout)
        fields = {el.key: el.content for el in slide_data.elements}
        _fill_placeholders(slide, fields, slide_data.layout_id)

    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()
