"""학과안내.pdf 를 장마다 따로 저장합니다. (표지·목차 쪽은 저장하지 않음)

장의 시작 쪽은 각 쪽 맨 윗줄이 'N장 제목' 인 곳으로 찾고,
다음 장 시작 직전까지를 한 장으로 봅니다. 1쪽 목차와 장 수가 맞는지도 확인합니다.

    python split_chapters.py             # 나누기
    python split_chapters.py --preview   # 저장하지 않고 페이지 범위만 보기
"""

import argparse
import logging
import re
import sys
from pathlib import Path

import pdfplumber
from pypdf import PdfReader, PdfWriter

logging.getLogger("pdfminer").setLevel(logging.ERROR)

BASE = Path(__file__).resolve().parent
SRC = BASE / "학과안내.pdf"
OUT_DIR = BASE / "output" / "학과안내_장별"
CHAPTER = re.compile(r"^(\d+)장\s+(.+)$")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="학과안내.pdf 장별로 나누기")
    parser.add_argument("--preview", action="store_true", help="저장하지 않고 페이지 범위만 보기")
    args = parser.parse_args()

    with pdfplumber.open(SRC) as pdf:
        texts = [(p.extract_text() or "").splitlines() for p in pdf.pages]

    toc = [m.group(0) for line in texts[0] if (m := re.search(r"\d+장\s+.+", line))]
    starts = []  # (쪽 번호 0부터, 장 번호, 제목)
    for i, lines in enumerate(texts):
        if lines and (m := CHAPTER.match(lines[0].strip())):
            starts.append((i, int(m.group(1)), m.group(2).strip()))

    if [f"{n}장 {t}" for _, n, t in starts] != toc:
        raise SystemExit(f"목차와 본문 장 제목이 다릅니다.\n목차: {toc}\n본문: {starts}")

    reader = PdfReader(SRC)
    if args.preview:
        print("[미리보기] 저장하지 않았습니다. 장별 페이지 범위:\n")
    else:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
    for k, (first, num, title) in enumerate(starts):
        last = starts[k + 1][0] - 1 if k + 1 < len(starts) else len(reader.pages) - 1
        path = OUT_DIR / f"학과안내_{num}장_{title.replace(' ', '')}.pdf"
        if not args.preview:
            writer = PdfWriter()
            for i in range(first, last + 1):
                writer.add_page(reader.pages[i])
            with open(path, "wb") as fh:
                writer.write(fh)
        pages = f"{first + 1}쪽" if first == last else f"{first + 1}~{last + 1}쪽"
        print(f"  {num}장 {title:<10} {pages:<6} → {path.name}")

    skipped = starts[0][0]  # 첫 장 앞의 쪽 수 (표지·목차)
    verb = "만들 파일" if args.preview else "저장"
    print(f"\n{len(starts)}개 {verb} → {OUT_DIR}  (표지·목차 {skipped}쪽은 제외)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
