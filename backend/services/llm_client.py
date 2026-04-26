import httpx
import json
import os

LLM_BASE  = os.getenv("LLM_BASE",    "http://127.0.0.1:8089/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL",   "")
TIMEOUT   = float(os.getenv("LLM_TIMEOUT", "60"))

REFINE_PROMPT = """아래 텍스트를 기업 보고서 문체로만 변환하세요.

규칙:
- 입력 내용만 사용하고 절대 내용을 추가하지 마세요
- 격식체(~하였습니다, ~되었습니다) 사용
- 수치와 핵심 키워드는 반드시 유지
- 출력은 변환된 텍스트만, 설명이나 마크다운 불필요

입력: {content}

출력:"""

STRUCTURE_PROMPT = """아래 원본 내용을 분석하여 PPT 슬라이드 구조를 JSON으로 생성하세요.

규칙:
- 슬라이드는 최대 {max_slides}개
- 각 슬라이드 텍스트는 명확하고 간결하게
- 첫 슬라이드는 반드시 표지(cover)
- 내용에 따라 장페이지(chapter), 본문(content), 불릿(bullets) 레이아웃 선택
- 출력은 JSON만, 코드블록이나 설명 없이

레이아웃 옵션:
- 표지A / 표지B / 표지C / 표지D  : fields = {제목, 부제목, 팀명, 날짜}
- 장페이지A / 장페이지B           : fields = {제목, 장번호}
- 내지A / 내지B                  : fields = {헤더, 본문}
- 항목구분표_나눔형 / 항목구분표_가로활용형 : fields = {헤더, 본문}

원본 내용:
{raw_text}

출력 JSON 형식:
{{"slides": [{{"layout_id": "표지A", "fields": {{"제목": "...", "부제목": "...", "팀명": "...", "날짜": "..."}}}}]}}"""


async def refine_text(content: str, context: str = "") -> str:
    prompt = REFINE_PROMPT.format(content=content)
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.post(
            f"{LLM_BASE}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 512,
                "temperature": 0.3,
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()


FILL_PROMPT = """아래 슬라이드 제목과 원문을 보고, 지정된 레이아웃에 맞게 필드를 채워 주세요.

제목: {title}
레이아웃: {layout_id}
원문:
{source_text}

규칙:
- 내지A / 내지B → {{"헤더": "<제목 그대로>", "본문": "<원문 핵심 요약, 최대 300자>"}}
- 장페이지A / 장페이지B / 장페이지C / 장페이지D → {{"제목": "<제목 그대로>", "장번호": ""}}
- 표지A / 표지B / 표지C / 표지D → {{"제목": "<제목 그대로>", "부제목": "<첫 문장>", "팀명": "", "날짜": ""}}
- 그 외 레이아웃 → {{"헤더": "<제목 그대로>", "본문": "<원문 핵심 요약, 최대 300자>"}}
- 출력은 JSON만, 코드블록이나 설명 없이

출력:"""


async def fill_outline(title: str, source_text: str, layout_id: str) -> dict:
    """
    슬라이드 1장 분량의 source_text를 받아 해당 레이아웃 필드를 채운다.

    layout_id에 따라 다른 필드 구조를 반환한다.
    LLM을 호출하지 않아도 결정되는 빈 필드(팀명, 날짜, 장번호)는
    빈 문자열로 직접 반환하여 불필요한 LLM 호출을 방지한다.
    """
    # LLM 없이 결정 가능한 경우 직접 반환
    if layout_id in ("장페이지A", "장페이지B", "장페이지C", "장페이지D"):
        return {"제목": title, "장번호": ""}

    if layout_id in ("표지A", "표지B", "표지C", "표지D"):
        # 부제목만 첫 문장으로 추출 (LLM 미호출)
        first_sentence = source_text.split(".")[ 0].strip()[:120] if source_text else ""
        return {"제목": title, "부제목": first_sentence, "팀명": "", "날짜": ""}

    # 내지 계열 및 그 외: LLM으로 본문 요약
    prompt = FILL_PROMPT.format(
        title=title,
        layout_id=layout_id,
        source_text=source_text[:800],
    )
    import json as _json
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.post(
            f"{LLM_BASE}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 512,
                "temperature": 0.2,
            },
        )
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"].strip()
        # JSON 블록 추출 시도 (IndexError 방어)
        if "```" in raw:
            parts = raw.split("```")
            if len(parts) >= 2:
                candidate = parts[1].strip()
                if candidate.startswith("json"):
                    candidate = candidate[4:].strip()
                raw = candidate
        try:
            return _json.loads(raw)
        except Exception:
            return {"헤더": title, "본문": source_text[:300]}


async def structure_content(raw_text: str, max_slides: int = 10) -> dict:
    prompt = STRUCTURE_PROMPT.format(raw_text=raw_text, max_slides=max_slides)
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.post(
            f"{LLM_BASE}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2048,
                "temperature": 0.2,
            },
        )
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"].strip()
        if "```" in raw:
            parts = raw.split("```")
            if len(parts) >= 2:
                candidate = parts[1].strip()
                raw = candidate[4:].strip() if candidate.startswith("json") else candidate
        return json.loads(raw)
