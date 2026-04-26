import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from fastapi import HTTPException, UploadFile

# 허용 확장자별 매직 바이트 (MIME 스푸핑 방지)
_MAGIC = {
    ".xlsx": [b"PK\x03\x04"],           # ZIP 기반
    ".csv":  [],                          # 텍스트 — 매직 없음
    ".docx": [b"PK\x03\x04"],
    ".pdf":  [b"%PDF"],
    ".pptx": [b"PK\x03\x04"],
}


def _safe_filename(filename: str) -> str:
    """경로 트래버설 문자 제거 — 순수 파일명만 반환."""
    return Path(filename).name


def _check_magic(data: bytes, ext: str) -> bool:
    magics = _MAGIC.get(ext, [])
    if not magics:
        return True
    return any(data[:len(m)] == m for m in magics)


async def validate_upload(file: UploadFile, allowed_exts: list[str], max_mb: int = 20) -> bytes:
    """파일을 읽어 bytes 반환. 크기/확장자/매직 바이트 위반 시 HTTPException."""
    filename = _safe_filename(file.filename or "")
    ext = os.path.splitext(filename)[1].lower()
    if ext not in [e.lower() for e in allowed_exts]:
        raise HTTPException(400, f"허용되지 않는 파일 형식입니다. 허용: {', '.join(allowed_exts)}")

    data = await file.read()
    max_bytes = max_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(413, f"파일 크기가 최대 허용 크기({max_mb}MB)를 초과합니다")

    if not _check_magic(data, ext):
        raise HTTPException(400, "파일 내용이 선언된 형식과 일치하지 않습니다")

    return data


@contextmanager
def temp_file(data: bytes, suffix: str):
    """with temp_file(data, '.xlsx') as path: 패턴으로 사용"""
    fd, path = tempfile.mkstemp(suffix=suffix)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        yield path
    finally:
        if os.path.exists(path):
            os.remove(path)
