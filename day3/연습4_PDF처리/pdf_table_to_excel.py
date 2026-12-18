"""장학금_공고.pdf 의 '신청 자격' 표를 output/장학금_신청자격.xlsx 로 옮기고,
원본 PDF와 행 수·내용이 같은지 확인합니다.

확인 방법
  ① 엑셀 행 수  vs  PDF에서 표로 읽은 행 수
  ② 엑셀 행 수  vs  PDF 본문 글자에서 '신청 자격'과 '유의 사항' 사이의 줄 수 (표 인식과 별개)
  ③ 엑셀 셀 내용을 다시 읽어 PDF 본문 각 줄과 글자 그대로 대조

    python pdf_table_to_excel.py             # 만들기
    python pdf_table_to_excel.py --preview   # 저장하지 않고 읽은 표만 보기
"""

import argparse
import logging
import sys
import unicodedata
from pathlib import Path

import pdfplumber
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

logging.getLogger("pdfminer").setLevel(logging.ERROR)  # 글꼴 정보 경고 숨김

BASE = Path(__file__).resolve().parent
SRC = BASE / "장학금_공고.pdf"
OUT = BASE / "output" / "장학금_신청자격.xlsx"


def find_table(pdf):
    """머리글이 '장학금명'으로 시작하는 표와 그 쪽의 본문 글자를 돌려줍니다."""
    for page in pdf.pages:
        for table in page.extract_tables():
            if table and table[0] and (table[0][0] or "").strip() == "장학금명":
                return table, page.extract_text()
    raise SystemExit("'신청 자격' 표를 찾지 못했습니다.")


def width(v):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in str(v or ""))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="장학금 신청 자격 표 → 엑셀")
    parser.add_argument("--preview", action="store_true", help="저장하지 않고 읽은 표만 보기")
    args = parser.parse_args()

    with pdfplumber.open(SRC) as pdf:
        table, text = find_table(pdf)
    rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in table]
    header, body = rows[0], rows[1:]

    if args.preview:
        print(f"[미리보기] 저장하지 않았습니다. PDF에서 읽은 표 ({len(body)}행 × {len(header)}열):\n")
        print("  " + " | ".join(header))
        for r in body:
            print("  " + " | ".join(r))
        note = " (이미 있음 → 덮어씀)" if OUT.exists() else ""
        print(f"\n만들 파일: {OUT}{note}")
        return 0

    wb = Workbook()
    ws = wb.active
    ws.title = "신청 자격"
    ws.append(header)
    for r in body:
        ws.append(r)  # 값은 PDF 글자 그대로 (숫자로 바꾸지 않음)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F3864")
        cell.alignment = Alignment(horizontal="center")
    for col in ws.columns:
        ws.column_dimensions[get_column_letter(col[0].column)].width = max(width(c.value) for c in col) + 4
    ws.freeze_panes = "A2"
    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)

    # ── 확인 ──
    saved = [[c if c is not None else "" for c in r] for r in load_workbook(OUT).active.iter_rows(values_only=True)]
    saved_body = saved[1:]

    lines = text.splitlines()
    start = lines.index("신청 자격") + 2  # 다음 줄은 머리글
    end = lines.index("유의 사항")
    text_rows = lines[start:end]

    mismatch = [(i + 1, " ".join(r), t) for i, (r, t) in enumerate(zip(saved_body, text_rows)) if " ".join(r) != t]

    print(f"저장: {OUT}\n")
    print(f"  ① PDF 표로 읽은 행   {len(body)}행")
    print(f"  ② PDF 본문 줄 수     {len(text_rows)}행  ('신청 자격'~'유의 사항' 사이, 머리글 제외)")
    print(f"     엑셀 데이터 행     {len(saved_body)}행  (+ 머리글 1행, 열 {len(header)}개: {', '.join(header)})")
    same = len(body) == len(text_rows) == len(saved_body)
    print(f"  → 행 수 {'같음' if same else '다름!'}")
    print(f"  ③ 내용 대조: {'모든 행이 글자까지 같음' if not mismatch and same else mismatch}")
    return 0 if same and not mismatch else 1


if __name__ == "__main__":
    sys.exit(main())
