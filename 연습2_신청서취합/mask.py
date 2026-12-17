"""참가자명단.xlsx 에서 개인정보를 가린 공유용 사본(참가자명단_공유용.xlsx)을 만듭니다.
원본 파일은 읽기만 하고 고치지 않습니다.

가림 규칙
- 이름: 첫 글자와 마지막 글자만 남기고 가운데를 * 로 (홍길동 → 홍*동, 남궁선우하늘 → 남****늘)
        두 글자 이름은 둘째 글자를 가림 (이준 → 이*)
- 연락처: 가운데 네 자리를 * 로 (010-1234-5678 → 010-****-5678)

    python mask.py             # 만들기
    python mask.py --preview   # 저장하지 않고 결과만 보기
"""

import argparse
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

from merge import draw_dept_chart

BASE = Path(__file__).resolve().parent
SRC = BASE / "참가자명단.xlsx"
OUT = BASE / "참가자명단_공유용.xlsx"

SHEETS = ["참가자명단", "삭제된 중복"]  # 이름·연락처가 들어 있는 시트


def mask_name(name):
    name = str(name)
    if len(name) <= 1:
        return name
    if len(name) == 2:
        return name[0] + "*"
    return name[0] + "*" * (len(name) - 2) + name[-1]


def mask_phone(phone):
    digits = re.sub(r"\D", "", str(phone))
    if len(digits) == 11:
        return f"{digits[:3]}-****-{digits[7:]}"
    if len(digits) == 10:  # 옛 번호 011-123-4567 형식
        return f"{digits[:3]}-***-{digits[6:]}"
    return "*" * len(str(phone))  # 알 수 없는 형식은 전부 가림


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="참가자명단 공유용 사본 만들기")
    parser.add_argument("--preview", action="store_true", help="저장하지 않고 결과만 보기")
    args = parser.parse_args()

    if not SRC.exists():
        raise SystemExit(f"{SRC.name} 이 없습니다. 먼저 신청서 취합을 실행하세요.")
    if OUT.resolve() == SRC.resolve():
        raise SystemExit("사본 경로가 원본과 같습니다.")

    wb = load_workbook(SRC)  # 메모리에만 올리고, 저장은 OUT 으로만 함
    changed = 0
    for sheet in SHEETS:
        ws = wb[sheet]
        header = [c.value for c in ws[1]]
        name_col = header.index("이름") + 1
        phone_col = header.index("연락처") + 1
        for row in range(2, ws.max_row + 1):
            for col, fn in ((name_col, mask_name), (phone_col, mask_phone)):
                cell = ws.cell(row, col)
                if cell.value not in (None, ""):
                    cell.value = fn(cell.value)
                    changed += 1

    # openpyxl은 기존 파일의 차트를 읽지 못하므로 다시 그림
    if "학과별 인원" in wb.sheetnames:
        draw_dept_chart(wb["학과별 인원"])

    if args.preview:
        original = load_workbook(SRC)["참가자명단"]
        masked = wb["참가자명단"]
        print("[미리보기] 저장하지 않았습니다. 앞 5명 비교:\n")
        for r in range(2, min(7, masked.max_row + 1)):
            print(f"  {original.cell(r, 2).value} {original.cell(r, 5).value}  →  "
                  f"{masked.cell(r, 2).value} {masked.cell(r, 5).value}")
        note = " (이미 있음 → 덮어씀)" if OUT.exists() else ""
        print(f"\n가릴 셀 {changed}개, 만들 파일: {OUT}{note}")
        print(f"원본 {SRC.name} 은 바뀌지 않습니다.")
        return 0

    wb.save(OUT)
    print(f"저장: {OUT}  (가린 셀 {changed}개)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
