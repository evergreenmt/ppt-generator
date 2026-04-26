#!/bin/bash
set -e
cd "$(dirname "$0")"

echo "=== PPT Generator 시작 ==="

# 백엔드
cd backend
.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8001 --reload &
BACKEND_PID=$!
cd ..

# 프론트엔드
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo "백엔드: http://localhost:8001"
echo "프론트엔드: http://localhost:3000"
echo "API 문서: http://localhost:8001/docs"
echo ""
echo "종료: Ctrl+C"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
