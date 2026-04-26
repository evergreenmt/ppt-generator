import io
import csv
import openpyxl
import chardet
from services.template_registry import get_layout


def _get_layout_keys(template_id: str, layout_id: str) -> list[str]:
    """레이아웃의 placeholder key 목록을 순서대로 반환."""
    layout = get_layout(template_id, layout_id)
    if not layout:
        return []
    return [ph["key"] for ph in layout["placeholders"]]


def _parse_rows(rows: list[list]) -> list[list]:
    """헤더 행 제거 후 데이터 행만 반환 (1열은 번호로 무시)."""
    # 첫 행이 헤더인지 확인: 두 번째 셀이 숫자인지 여부로 판단
    result = []
    for row in rows:
        if not row or len(row) < 2:
            continue
        # 첫 행이 헤더인 경우 건너뜀
        second_cell = str(row[1]).strip() if row[1] is not None else ""
        # layout_id처럼 보이지 않는 헤더 행 제거 (예: "layout_id" 문자열 자체)
        if second_cell.lower() in ("layout_id", "레이아웃", "layout"):
            continue
        result.append(row)
    return result


def _rows_from_xlsx(data: bytes) -> list[list]:
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    ws = wb.active
    rows = []
    for row in ws.iter_rows(values_only=True):
        rows.append(list(row))
    wb.close()
    return rows


def _rows_from_csv(data: bytes) -> list[list]:
    """UTF-8-sig → cp949 → chardet 순서로 디코딩 시도."""
    text = None
    for enc in ("utf-8-sig", "cp949"):
        try:
            text = data.decode(enc)
            break
        except (UnicodeDecodeError, LookupError):
            pass

    if text is None:
        detected = chardet.detect(data)
        enc = detected.get("encoding") or "utf-8"
        text = data.decode(enc, errors="replace")

    reader = csv.reader(io.StringIO(text))
    return [list(row) for row in reader]


def parse_excel(data: bytes, template_id: str) -> list[dict]:
    """
    .xlsx 또는 .csv 바이트를 받아 슬라이드 field dict 목록 반환.
    반환: [{"layout_id": str, "fields": {key: value}, "warnings": [str]}, ...]

    컬럼 구조: 1열=무시(번호), 2열=layout_id, 3열~=해당 레이아웃 placeholder 순서대로
    CSV 인코딩: utf-8-sig → cp949 → chardet 순서로 시도
    layout_id가 template_registry에 없으면 warnings에 추가하고 해당 행 건너뜀
    """
    # 파일 형식 감지: xlsx/docx 모두 PK지만 확장자 힌트 없으므로 openpyxl 파싱 시도 후 fallback
    is_xlsx = data[:4] == b"PK\x03\x04"

    if is_xlsx:
        try:
            raw_rows = _rows_from_xlsx(data)
        except Exception:
            # ZIP이지만 xlsx가 아닌 경우 (예: docx 오업로드)
            from fastapi import HTTPException
            raise HTTPException(400, "xlsx 파일을 열 수 없습니다. 올바른 Excel 파일인지 확인하세요")
    else:
        raw_rows = _rows_from_csv(data)

    data_rows = _parse_rows(raw_rows)

    if not data_rows:
        from fastapi import HTTPException
        raise HTTPException(422, "데이터 행을 찾을 수 없습니다. 파일에 내용이 있는지 확인하세요")

    results = []
    for row in data_rows:
        # 1열=번호(무시), 2열=layout_id
        layout_id = str(row[1]).strip() if len(row) > 1 and row[1] is not None else ""
        if not layout_id:
            continue

        keys = _get_layout_keys(template_id, layout_id)
        warnings = []

        if not keys:
            warnings.append(
                f"layout_id '{layout_id}'을(를) template_registry에서 찾을 수 없어 건너뜁니다"
            )
            continue

        # 3열~부터 placeholder 순서대로 매핑
        fields = {}
        value_cols = row[2:]
        for i, key in enumerate(keys):
            if i < len(value_cols) and value_cols[i] is not None:
                fields[key] = str(value_cols[i]).strip()
            else:
                fields[key] = ""

        results.append({
            "layout_id": layout_id,
            "fields": fields,
            "warnings": warnings,
        })

    return results
