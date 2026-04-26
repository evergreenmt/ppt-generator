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
        # JSON 블록 추출 시도
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
