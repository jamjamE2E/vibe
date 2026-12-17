"""신청서/ 폴더의 엑셀 파일을 하나로 합쳐 참가자명단.xlsx 로 저장합니다.

- '전화번호' 열은 '연락처'로 통일, 위쪽 제목 줄과 빈 행은 버림
- 이름과 연락처가 같으면 중복으로 보고 한 번만 남김 (가장 먼저 신청한 행)
  연락처는 하이픈 유무와 상관없이 숫자만 비교
- 지운 중복 행은 '삭제된 중복' 시트에 기록
- 학년이 빈 행은 '학년 누락'으로 표시

    python merge.py             # 만들기
    python merge.py --preview   # 저장하지 않고 결과만 보기
"""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parent
SRC = BASE / "신청서"
OUT = BASE / "참가자명단.xlsx"

COLUMNS = ["이름", "학과", "학년", "연락처", "신청일"]
ALIASES = {"전화번호": "연락처"}

RED = PatternFill("solid", fgColor="F8CBAD")
HEADER = PatternFill("solid", fgColor="1F3864")  # 남색
BAR_COLOR = "257DE0"


def clean_phone(value):
    """(표시용 010-0000-0000, 비교용 숫자만)"""
    digits = re.sub(r"\D", "", str(value or ""))
    if len(digits) == 11:
        return f"{digits[:3]}-{digits[3:7]}-{digits[7:]}", digits
    return str(value or "").strip(), digits


def to_date(value):
    if isinstance(value, datetime):
        return value.date()
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return value


def read_file(path: Path):
    """(행 목록, 버린 빈 행 수)"""
    ws = load_workbook(path, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    # '이름'이 들어 있는 행을 열 이름 행으로 봄 (위쪽 제목 줄은 건너뜀)
    header_idx = next(i for i, r in enumerate(rows) if "이름" in [str(v).strip() for v in r if v])
    header = [ALIASES.get(str(v).strip(), str(v).strip()) if v else None for v in rows[header_idx]]
    col = {name: header.index(name) for name in COLUMNS}

    records, blanks = [], 0
    for excel_row, r in enumerate(rows[header_idx + 1:], start=header_idx + 2):
        if all(v is None or str(v).strip() == "" for v in r):
            blanks += 1
            continue
        phone, digits = clean_phone(r[col["연락처"]])
        grade = r[col["학년"]]
        records.append({
            "이름": str(r[col["이름"]]).strip(),
            "학과": re.sub(r"\s+", "", str(r[col["학과"]] or "")),
            "학년": grade if grade not in (None, "") else None,
            "연락처": phone,
            "신청일": to_date(r[col["신청일"]]),
            "원본파일": path.name,
            "원본행": excel_row,
            "_digits": digits,
        })
    return records, blanks


def display_width(value):
    """엑셀 열 너비 단위로 본 글자 폭: 한글 등 전각 문자는 2칸."""
    if value is None:
        return 0
    if hasattr(value, "strftime"):
        return 10  # yyyy-mm-dd
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in str(value))


def style_sheet(ws, filter_on=True):
    """머리글: 굵게, 남색 배경, 흰 글자 / 열 너비는 내용에 맞게 / 첫 행 고정."""
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 22
    for col in ws.columns:
        widest = max(display_width(c.value) for c in col)
        extra = 4 if filter_on else 2  # 필터 단추 자리
        ws.column_dimensions[get_column_letter(col[0].column)].width = widest + extra
    ws.freeze_panes = "A2"
    if filter_on:
        ws.auto_filter.ref = ws.dimensions


def add_chart_sheet(wb, people):
    """학과별 인원 표 + 가로 막대 차트 (많은 학과가 위)."""
    counts = Counter(r["학과"] for r in people)
    ws = wb.create_sheet("학과별 인원")
    ws.append(["학과", "인원"])
    # 가로 막대는 아래에서 위로 그려지므로, 적은 순으로 넣어야 많은 학과가 위에 옴
    for dept, n in sorted(counts.items(), key=lambda kv: (kv[1], kv[0])):
        ws.append([dept, n])
    ws.append(["합계", sum(counts.values())])
    ws.cell(ws.max_row, 1).font = ws.cell(ws.max_row, 2).font = Font(bold=True)
    style_sheet(ws, filter_on=False)
    draw_dept_chart(ws)


def draw_dept_chart(ws):
    """'학과별 인원' 시트의 표(A:B, 마지막 행은 합계)로 가로 막대 차트를 그립니다."""
    last = ws.max_row - 1  # 합계 행은 차트에서 뺌
    chart = BarChart()
    chart.type = "bar"
    chart.title = "학과별 참가 인원 (명)"
    chart.title.overlay = False  # 제목이 막대 위에 겹치지 않게
    chart.legend = None  # 계열이 하나라 범례 불필요
    chart.gapWidth = 60
    chart.add_data(Reference(ws, min_col=2, min_row=1, max_row=last), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last))
    series = chart.series[0]
    series.graphicalProperties.solidFill = BAR_COLOR
    series.graphicalProperties.line.noFill = True
    series.dLbls = DataLabelList()
    series.dLbls.showVal = True
    for flag in ("showSerName", "showCatName", "showLegendKey", "showPercent"):
        setattr(series.dLbls, flag, False)
    chart.y_axis.majorUnit = 1
    chart.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E7E7E7"))
    chart.y_axis.delete = False
    chart.x_axis.delete = False
    chart.width, chart.height = 18, 10
    ws.add_chart(chart, "D2")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="신청서 취합 → 참가자명단.xlsx")
    parser.add_argument("--preview", action="store_true", help="저장하지 않고 결과만 보기")
    args = parser.parse_args()

    files = sorted(f for f in SRC.glob("*.xlsx") if not f.name.startswith("~$"))
    records, blank_rows = [], 0
    for f in files:
        recs, blanks = read_file(f)
        records.extend(recs)
        blank_rows += blanks

    # 신청일이 빠른 순으로 보면서, 이미 나온 (이름, 연락처)는 중복으로 뺌
    ordered = sorted(records, key=lambda r: (str(r["신청일"]), r["원본파일"], r["원본행"]))
    kept, removed, first_seen = [], [], {}
    for rec in ordered:
        key = (rec["이름"], rec["_digits"])
        if key in first_seen:
            rec["_kept"] = first_seen[key]
            removed.append(rec)
        else:
            first_seen[key] = rec
            kept.append(rec)
    kept.sort(key=lambda r: (r["원본파일"], r["원본행"]))  # 명단은 원본 파일 순서로

    wb = Workbook()
    ws = wb.active
    ws.title = "참가자명단"
    ws.append(["번호"] + COLUMNS + ["원본파일", "비고"])
    for i, rec in enumerate(kept, 1):
        note = "학년 누락" if rec["학년"] is None else ""
        ws.append([i] + [rec[c] for c in COLUMNS] + [rec["원본파일"], note])
        row = ws.max_row
        ws.cell(row, 6).number_format = "yyyy-mm-dd"
        if rec["학년"] is None:
            ws.cell(row, 4).value = "누락"
            ws.cell(row, 4).fill = RED
            ws.cell(row, 4).font = Font(color="C00000", bold=True)
    style_sheet(ws)

    ws2 = wb.create_sheet("삭제된 중복")
    ws2.append(COLUMNS + ["원본파일", "원본행", "남긴 행"])
    for rec in removed:
        k = rec["_kept"]
        ws2.append([rec[c] for c in COLUMNS] + [
            rec["원본파일"], rec["원본행"],
            f"{k['원본파일']} {k['원본행']}행 ({k['신청일']:%m-%d} 신청)",
        ])
        ws2.cell(ws2.max_row, 5).number_format = "yyyy-mm-dd"
    style_sheet(ws2)

    add_chart_sheet(wb, kept)

    if args.preview:
        note = " (이미 있음 → 덮어씀)" if OUT.exists() else ""
        print(f"[미리보기] 저장하지 않았습니다. 만들 파일: {OUT}{note}\n")
    else:
        wb.save(OUT)
        print(f"저장: {OUT}\n")
    print(f"원본 파일      {len(files)}개")
    print(f"원본 총 행 수  {len(records)}행  (빈 행 {blank_rows}개는 따로 버림)")
    print(f"중복 수        {len(removed)}행  → '삭제된 중복' 시트")
    for rec in removed:
        k = rec["_kept"]
        print(f"    {rec['이름']} {rec['연락처']}  {rec['원본파일']} 삭제, {k['원본파일']} 남김")
    print(f"최종 인원      {len(kept)}명")
    return 0


if __name__ == "__main__":
    sys.exit(main())
