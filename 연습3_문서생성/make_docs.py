"""수료증_번호_템플릿.docx 의 {{ }} 자리를 참가자 명단 값으로 채워 사람마다 수료증을 만듭니다.

- 수료번호: 이름 가나다순으로 dcu-ai-2026-001 부터 (이름이 같으면 학과순)
- 결과: output/수료증/수료증_이름.docx
  동명이인은 학과를 붙임: 수료증_이름_학과.docx (학과까지 같으면 _2, _3 …)
- 발급대장: output/발급대장.xlsx (수료번호, 이름, 학과, 발급일, 파일이름) — 전체 실행 때만 저장
- 학년이 '미기재' 등 숫자가 아니면 '소속' 줄에서 학년 부분을 뺌

    python make_docs.py --limit 3     # 앞에서 3명만 (확인용)
    python make_docs.py --names 남궁선우하늘 류유나   # 지정한 사람만 (확인용)
    python make_docs.py               # 전체
    python make_docs.py --preview     # 만들지 않고 목록만 보기
"""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

from docx import Document
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / "templates" / "수료증_번호_템플릿.docx"
ROSTER = BASE / "참가자명단_백업.xlsx"
OUT_DIR = BASE / "output" / "수료증"
LEDGER = BASE / "output" / "발급대장.xlsx"

ISSUE_DATE = date(2026, 12, 17)
NUMBER_FORMAT = "dcu-ai-2026-{:03d}"
COMMON = {
    "과정명": "AI 부트캠프 중급과정",
    "발급일": f"{ISSUE_DATE.year}년 {ISSUE_DATE.month}월 {ISSUE_DATE.day}일",
}
PLACEHOLDER = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")


def read_roster():
    ws = load_workbook(ROSTER, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    header = [str(h).strip() for h in rows[0]]
    people = []
    for r in rows[1:]:
        if all(v in (None, "") for v in r):
            continue
        people.append({h: ("" if v is None else str(v).strip()) for h, v in zip(header, r)})
    return people


def values_for(person):
    vals = {**COMMON, **person}
    if not vals.get("학년", "").isdigit():
        vals["학년"] = None  # 학년 미기재 → 학년 부분을 통째로 뺌
    return vals


def fill_paragraph(paragraph, vals):
    text = "".join(run.text for run in paragraph.runs)
    if "{{" not in text:
        return
    if vals.get("학년") is None:
        text = re.sub(r"\s*\{\{\s*학년\s*\}\}\s*학년", "", text)

    def repl(m):
        key = m.group(1)
        if key not in vals or vals[key] is None:
            raise KeyError(f"명단에 '{key}' 값이 없습니다")
        return vals[key]

    new_text = PLACEHOLDER.sub(repl, text)
    # 서식은 첫 run 것을 유지하고 나머지 run은 비움 (자리표시가 run 여러 개에 걸쳐 있어도 처리)
    paragraph.runs[0].text = new_text
    for run in paragraph.runs[1:]:
        run.text = ""


def all_paragraphs(doc):
    yield from doc.paragraphs
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from cell.paragraphs
    for section in doc.sections:
        for part in (section.header, section.footer):
            yield from part.paragraphs


def make_one(person, path):
    doc = Document(TEMPLATE)
    vals = values_for(person)
    for p in all_paragraphs(doc):
        fill_paragraph(p, vals)
    left = [p.text for p in all_paragraphs(doc) if "{{" in p.text]
    if left:
        raise ValueError(f"채우지 못한 자리: {left}")
    doc.save(path)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="참가자별 수료증 만들기")
    parser.add_argument("--limit", type=int, help="앞에서 N명만 만들기 (확인용)")
    parser.add_argument("--names", nargs="+", help="이 이름의 사람만 만들기 (확인용)")
    parser.add_argument("--preview", action="store_true", help="만들지 않고 목록만 보기")
    args = parser.parse_args()

    # 이름 가나다순(같으면 학과순)으로 정렬해 수료번호를 매김
    people = sorted(read_roster(), key=lambda p: (p["이름"], p["학과"]))
    for i, person in enumerate(people, 1):
        person["수료번호"] = NUMBER_FORMAT.format(i)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 파일 이름·번호는 전체 명단 기준으로 정함 → --limit 으로 만들어도 바뀌지 않음
    # 동명이인은 모두 학과를 붙이고(수료증_김민준_경영학과), 학과까지 같으면 _2, _3 …
    name_count = Counter(p["이름"] for p in people)
    seen = Counter()
    jobs = []
    for person in people:
        stem = person["이름"]
        if name_count[stem] > 1:
            stem += f"_{person['학과']}"
        seen[stem] += 1
        suffix = "" if seen[stem] == 1 else f"_{seen[stem]}"
        jobs.append((person, OUT_DIR / f"수료증_{stem}{suffix}.docx"))

    targets = jobs
    if args.names:
        targets = [j for j in targets if j[0]["이름"] in args.names]
        missing = set(args.names) - {p["이름"] for p, _ in targets}
        if missing:
            print("명단에 없는 이름:", ", ".join(sorted(missing)))
    if args.limit:
        targets = targets[: args.limit]
    if args.preview:
        print("[미리보기] 아직 아무 파일도 만들지 않았습니다.\n")
    for person, path in targets:
        if not args.preview:
            make_one(person, path)
        grade = person["학년"] if person["학년"].isdigit() else f"학년 {person['학년'] or '없음'} → 생략"
        print(f"  {person['수료번호']}  {path.name:<24} {person['학과']} / {grade}")

    if args.preview:
        existing = sum(1 for _, p in targets if p.exists())
        print(f"\n만들 수료증 {len(targets)}개 → {OUT_DIR}")
        if existing:
            print(f"이미 있는 파일 {existing}개는 덮어씁니다.")
        if not (args.limit or args.names):
            print(f"발급대장도 저장합니다 → {LEDGER}")
        return 0

    print(f"\n{len(targets)}개 만듦 → {OUT_DIR}")
    if args.limit or args.names:
        print("전체를 만들려면: python make_docs.py  (발급대장은 전체 실행 때만 저장)")
        return 0

    write_ledger(jobs)
    print(f"발급대장 저장 → {LEDGER}")
    made = {path.name for _, path in jobs}
    stale = sorted(f.name for f in OUT_DIR.glob("*.docx") if f.name not in made)
    if stale:
        print("이번 명단에 없는 예전 파일 (지우지 않음):", ", ".join(stale))
    return 0


def display_width(value):
    if hasattr(value, "strftime"):
        return 10
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in str(value or ""))


def write_ledger(jobs):
    wb = Workbook()
    ws = wb.active
    ws.title = "발급대장"
    ws.append(["수료번호", "이름", "학과", "발급일", "파일이름"])
    for person, path in jobs:
        ws.append([person["수료번호"], person["이름"], person["학과"], ISSUE_DATE, path.name])
        ws.cell(ws.max_row, 4).number_format = "yyyy-mm-dd"
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F3864")
        cell.alignment = Alignment(horizontal="center")
    for col in ws.columns:
        ws.column_dimensions[get_column_letter(col[0].column)].width = max(map(display_width, (c.value for c in col))) + 4
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(LEDGER)


if __name__ == "__main__":
    sys.exit(main())
