# PPT Generator

회사 전용 스타일의 PPT를 웹에서 자동 생성하는 도구

## 실행

```bash
# 백엔드 (터미널 1)
cd backend
.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8001 --reload

# 프론트엔드 (터미널 2)
cd frontend
npm run dev -- --port 3000
```

- 프론트엔드: http://localhost:3000
- API 문서: http://localhost:8001/docs
- LLM: OpenAI-compatible API (로컬 llama.cpp / vLLM / Ollama 등)

## 현재 기능

- 템플릿 A/B 선택
- 레이아웃 4종: 표지A, 장페이지A, 내지A(텍스트), 내지B(불릿)
- 슬라이드 추가/삭제/드래그 순서변경
- 우측 패널 텍스트 편집 + 폰트 크기 슬라이더
- 캔버스 미리보기 (자동 스케일)
- AI 자동 생성 (로컬 LLM — OpenAI-compatible)
- AI 다듬기 (개별 텍스트 보고서 문체 변환)
- .pptx 다운로드

## LLM 설정

`backend/.env.example`을 복사해 `.env`로 만들고 환경에 맞게 수정하세요.

```bash
cp backend/.env.example backend/.env
```

```env
LLM_BASE=http://127.0.0.1:8089/v1   # llama.cpp / vLLM / Ollama 엔드포인트
LLM_MODEL=your-model-name            # 사용할 모델명
LLM_API_KEY=your-api-key             # API 키 (없으면 빈 값)
```

OpenAI-compatible API라면 어떤 로컬 LLM 서버든 연결 가능합니다.

## 실제 템플릿 적용

실제 회사 .pptx 파일을 `backend/templates/` 에 넣고 `template_registry.py` 의 레이아웃 매핑을 수정하세요.

## 디렉토리 구조

```
ppt-generator/
├── backend/
│   ├── main.py
│   ├── routers/         templates / generate / export
│   ├── services/        llm_client / pptx_generator / template_registry
│   ├── models/          slide.py
│   └── templates/       .pptx 파일 + 메타 JSON
└── frontend/
    └── src/
        ├── components/  Toolbar / SlidePanel / SlideCanvas / EditPanel
        ├── api/         client.js
        └── stores/      useStore.js
```
