"""output/수료증/ 의 수료증을 이름순(가나다)으로 합쳐 output/수료증_전체.pdf 로 저장합니다.

1) Word 파일(.docx) 중 PDF가 없거나 PDF보다 새로 고친 것은 먼저 PDF로 바꿈 (Word 필요)
2) PDF를 이름순으로 합치고, 사람마다 책갈피(이름)를 넣음

    python merge_pdfs.py             # 만들기
    python merge_pdfs.py --preview   # 만들지 않고 할 일만 보기
"""

import argparse
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

BASE = Path(__file__).resolve().parent
SRC = BASE / "output" / "수료증"
OUT = BASE / "output" / "수료증_전체.pdf"

# 파일 목록(한 줄에 하나)을 받아 Word로 PDF를 만드는 PowerShell 스크립트
CONVERT_PS = r"""
$files = Get-Content -LiteralPath $args[0] -Encoding UTF8
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
  foreach ($f in $files) {
    $d = $w.Documents.Open($f, $false, $true)
    $d.SaveAs2([IO.Path]::ChangeExtension($f, '.pdf'), 17)
    $d.Close($false)
  }
} finally {
  $w.Quit()
  [void][Runtime.InteropServices.Marshal]::ReleaseComObject($w)
}
"""


def needs_pdf(docx: Path) -> bool:
    pdf = docx.with_suffix(".pdf")
    return not pdf.exists() or pdf.stat().st_mtime < docx.stat().st_mtime


def convert(docs):
    listfile = SRC / "_변환목록.txt"
    script = SRC / "_변환.ps1"
    listfile.write_text("\n".join(str(d) for d in docs), encoding="utf-8")
    script.write_text(CONVERT_PS, encoding="utf-8-sig")
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), str(listfile)],
            check=True,
        )
    finally:
        listfile.unlink(missing_ok=True)
        script.unlink(missing_ok=True)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="수료증 PDF 합치기")
    parser.add_argument("--preview", action="store_true", help="만들지 않고 할 일만 보기")
    args = parser.parse_args()

    docs = sorted(SRC.glob("수료증_*.docx"))
    to_convert = [d for d in docs if needs_pdf(d)]
    names = sorted({p.stem for p in docs} | {p.stem for p in SRC.glob("수료증_*.pdf")})
    if not names:
        print(f"수료증이 없습니다: {SRC}\n먼저 수료증 만들기를 실행하세요.")
        return 1

    if args.preview:
        print("[미리보기] 아직 아무 파일도 만들지 않았습니다.\n")
        print(f"  Word → PDF 변환할 파일: {len(to_convert)}개" + (" (Word가 잠시 뒤에서 실행됩니다)" if to_convert else ""))
        print(f"  합칠 순서 ({len(names)}명): {', '.join(n.removeprefix('수료증_') for n in names[:5])}"
              + (f" … {names[-1].removeprefix('수료증_')}" if len(names) > 5 else ""))
        note = " (이미 있음 → 덮어씀)" if OUT.exists() else ""
        print(f"  만들 파일: {OUT}{note}")
        return 0

    if to_convert:
        print(f"Word → PDF 변환 중… ({len(to_convert)}개, 잠시 기다려 주세요)")
        convert(to_convert)

    files = sorted(SRC.glob("수료증_*.pdf"), key=lambda p: p.stem)
    writer = PdfWriter()
    for f in files:
        start = len(writer.pages)
        for page in PdfReader(f).pages:
            writer.add_page(page)
        writer.add_outline_item(title=f.stem.removeprefix("수료증_"), page_number=start)

    with open(OUT, "wb") as fh:
        writer.write(fh)
    print(f"{len(files)}개 파일, {len(writer.pages)}쪽 → {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
