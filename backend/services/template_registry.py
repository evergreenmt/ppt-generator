# 실제 HS효성 템플릿 기반 레이아웃 레지스트리
# preview 색상은 근사값 (실제 PPTX는 원본 템플릿 그대로)

_COVER_FIELDS = [
    {"key": "제목",   "label": "문서 제목",   "type": "text",     "maxlen": 60,  "fontSize": 40, "bold": True},
    {"key": "부제목", "label": "부제목/설명",  "type": "textarea", "maxlen": 120, "fontSize": 20},
    {"key": "팀명",   "label": "부문/팀명",   "type": "text",     "maxlen": 40,  "fontSize": 14},
    {"key": "날짜",   "label": "날짜",       "type": "text",     "maxlen": 20,  "fontSize": 14},
]

_CHAPTER_FIELDS = [
    {"key": "장번호", "label": "장 번호 (예: Chapter 1)", "type": "text", "maxlen": 30, "fontSize": 18},
    {"key": "제목",  "label": "장 제목",                 "type": "text", "maxlen": 60, "fontSize": 44, "bold": True},
]

_CONTENT_FIELDS = [
    {"key": "헤더", "label": "슬라이드 제목 (헤더)", "type": "text",     "maxlen": 60,  "fontSize": 22, "bold": True},
    {"key": "본문", "label": "본문 내용",            "type": "textarea", "maxlen": 800, "fontSize": 16},
]

# 미리보기 좌표 (실제 template에서 파싱된 값 그대로 사용)
_COVER_PREVIEW = {
    "bg": "#1B3A6B",  # HS효성 다크 블루 근사
    "elements": [
        {"key": "제목",   "x": 3.6,  "y": 5.2,  "w": 64.3, "h": 31.4, "fontSize": 40, "bold": True, "color": "#FFFFFF"},
        {"key": "부제목", "x": 3.6,  "y": 42.2, "w": 64.4, "h": 15.1, "fontSize": 20, "color": "#CCDDEE"},
        {"key": "팀명",   "x": 4.0,  "y": 91.9, "w": 42.8, "h": 2.5,  "fontSize": 11, "color": "#AABBCC"},
        {"key": "날짜",   "x": 90.8, "y": 91.9, "w": 6.0,  "h": 2.0,  "fontSize": 11, "color": "#AABBCC"},
    ],
}

_CHAPTER_PREVIEW = {
    "bg": "#1B3A6B",
    "elements": [
        {"key": "장번호", "x": 3.6,  "y": 5.2,  "w": 33.8, "h": 31.5, "fontSize": 18, "color": "#AABBCC"},
        {"key": "제목",  "x": 3.6,  "y": 82.1, "w": 64.3, "h": 12.2, "fontSize": 36, "bold": True, "color": "#FFFFFF"},
    ],
}

_CONTENT_PREVIEW = {
    "bg": "#FFFFFF",
    "header_bg": "#1B3A6B",
    "elements": [
        {"key": "헤더", "x": 4.3,  "y": 4.1,  "w": 67.0, "h": 10.8, "fontSize": 20, "bold": True, "color": "#FFFFFF", "header": True},
        {"key": "본문", "x": 4.3,  "y": 15.0, "w": 67.0, "h": 6.8,  "fontSize": 15, "color": "#333333"},
    ],
}

LAYOUTS = {
    "HS효성": {
        "template_id": "HS효성",
        "name": "HS효성 표준 템플릿",
        "layouts": [
            # === 표지 계열 ===
            {"id": "표지A", "name": "표지 A", "group": "표지",
             "placeholders": _COVER_FIELDS, "preview": _COVER_PREVIEW},
            {"id": "표지B", "name": "표지 B", "group": "표지",
             "placeholders": _COVER_FIELDS, "preview": _COVER_PREVIEW},
            {"id": "표지C", "name": "표지 C", "group": "표지",
             "placeholders": _COVER_FIELDS, "preview": _COVER_PREVIEW},
            {"id": "표지D", "name": "표지 D", "group": "표지",
             "placeholders": _COVER_FIELDS, "preview": _COVER_PREVIEW},

            # === 장페이지 계열 ===
            {"id": "장페이지A", "name": "장페이지 A", "group": "장페이지",
             "placeholders": _CHAPTER_FIELDS, "preview": _CHAPTER_PREVIEW},
            {"id": "장페이지B", "name": "장페이지 B", "group": "장페이지",
             "placeholders": _CHAPTER_FIELDS, "preview": _CHAPTER_PREVIEW},
            {"id": "장페이지C", "name": "장페이지 C", "group": "장페이지",
             "placeholders": _CHAPTER_FIELDS, "preview": _CHAPTER_PREVIEW},
            {"id": "장페이지D", "name": "장페이지 D", "group": "장페이지",
             "placeholders": _CHAPTER_FIELDS, "preview": _CHAPTER_PREVIEW},

            # === 내지 (본문) ===
            {"id": "내지A", "name": "내지 A", "group": "내지",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},
            {"id": "내지B", "name": "내지 B", "group": "내지",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},

            # === 항목구분표 ===
            {"id": "항목구분표_나눔형",   "name": "항목구분표 (나눔형)",   "group": "항목구분",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},
            {"id": "항목구분표_가로활용형", "name": "항목구분표 (가로활용형)", "group": "항목구분",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},
            {"id": "항목구분표_순환형A",  "name": "항목구분표 (순환형A)",  "group": "항목구분",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},
            {"id": "항목구분표_순환형B",  "name": "항목구분표 (순환형B)",  "group": "항목구분",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},

            # === 인포그래픽 ===
            {"id": "인포그래픽A", "name": "인포그래픽 A", "group": "인포그래픽",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},
            {"id": "인포그래픽B", "name": "인포그래픽 B", "group": "인포그래픽",
             "placeholders": _CONTENT_FIELDS, "preview": _CONTENT_PREVIEW},

            # === 이벤트성 페이지 ===
            {"id": "이벤트A", "name": "이벤트 페이지 A", "group": "이벤트",
             "placeholders": [
                 {"key": "제목",   "label": "메인 제목",   "type": "text",     "maxlen": 60,  "fontSize": 36, "bold": True},
                 {"key": "소제목", "label": "소제목",      "type": "text",     "maxlen": 40,  "fontSize": 14},
                 {"key": "항목1",  "label": "항목 1",     "type": "text",     "maxlen": 30,  "fontSize": 14},
                 {"key": "항목2",  "label": "항목 2",     "type": "text",     "maxlen": 30,  "fontSize": 14},
                 {"key": "본문",   "label": "우측 본문",   "type": "textarea", "maxlen": 400, "fontSize": 15},
             ],
             "preview": _CONTENT_PREVIEW},
            {"id": "이벤트D", "name": "이벤트 페이지 D", "group": "이벤트",
             "placeholders": [
                 {"key": "제목",   "label": "메인 문구",  "type": "textarea", "maxlen": 100, "fontSize": 28, "bold": True},
                 {"key": "부제목", "label": "부제목",     "type": "text",     "maxlen": 60,  "fontSize": 18},
                 {"key": "날짜",   "label": "날짜/구분",  "type": "text",     "maxlen": 30,  "fontSize": 14},
             ],
             "preview": _CHAPTER_PREVIEW},

            # === 목차 ===
            {"id": "목차_가로형", "name": "목차 (가로형)", "group": "목차",
             "placeholders": [
                 {"key": "제목",   "label": "목차 제목",   "type": "text", "maxlen": 30, "fontSize": 20},
                 {"key": "장1번호", "label": "1장 번호",   "type": "text", "maxlen": 10, "fontSize": 18},
                 {"key": "장1제목", "label": "1장 제목",   "type": "text", "maxlen": 30, "fontSize": 16},
                 {"key": "장1내용", "label": "1장 내용",   "type": "textarea", "maxlen": 200, "fontSize": 13},
                 {"key": "장2번호", "label": "2장 번호",   "type": "text", "maxlen": 10, "fontSize": 18},
                 {"key": "장2제목", "label": "2장 제목",   "type": "text", "maxlen": 30, "fontSize": 16},
                 {"key": "장2내용", "label": "2장 내용",   "type": "textarea", "maxlen": 200, "fontSize": 13},
                 {"key": "장3번호", "label": "3장 번호",   "type": "text", "maxlen": 10, "fontSize": 18},
                 {"key": "장3제목", "label": "3장 제목",   "type": "text", "maxlen": 30, "fontSize": 16},
                 {"key": "장3내용", "label": "3장 내용",   "type": "textarea", "maxlen": 200, "fontSize": 13},
                 {"key": "장4번호", "label": "4장 번호",   "type": "text", "maxlen": 10, "fontSize": 18},
                 {"key": "장4제목", "label": "4장 제목",   "type": "text", "maxlen": 30, "fontSize": 16},
                 {"key": "장4내용", "label": "4장 내용",   "type": "textarea", "maxlen": 200, "fontSize": 13},
             ],
             "preview": _CONTENT_PREVIEW},
        ],
    }
}


def get_templates():
    return [{"template_id": k, "name": v["name"]} for k, v in LAYOUTS.items()]


def get_template(template_id: str):
    return LAYOUTS.get(template_id)


def get_layout(template_id: str, layout_id: str):
    tmpl = LAYOUTS.get(template_id)
    if not tmpl:
        return None
    return next((l for l in tmpl["layouts"] if l["id"] == layout_id), None)
