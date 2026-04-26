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
- LLM: Gemma 4 31B @ localhost:8089

## 현재 기능

- 템플릿 A/B 선택
- 레이아웃 4종: 표지A, 장페이지A, 내지A(텍스트), 내지B(불릿)
- 슬라이드 추가/삭제/드래그 순서변경
- 우측 패널 텍스트 편집 + 폰트 크기 슬라이더
- 캔버스 미리보기 (자동 스케일)
- AI 자동 생성 (Gemma 4 31B)
- AI 다듬기 (개별 텍스트 보고서 문체 변환)
- .pptx 다운로드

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
