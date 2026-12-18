"""sample_downloads 폴더의 파일을 확장자별 하위 폴더로 정리합니다.

기본은 미리보기(dry-run)로, 어디로 옮길지 목록만 보여줍니다.
실제로 옮기려면 --apply 를 붙이세요.

    python organize.py                      # 미리보기
    python organize.py --apply              # 실제 이동
    python organize.py 다른폴더 --apply      # 다른 폴더 대상
"""

import argparse
import shutil
import sys
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".heic", ".ico"},
    "Documents": {".pdf", ".doc", ".docx", ".hwp", ".hwpx", ".txt", ".md", ".rtf", ".odt"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".tsv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".key", ".odp"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg"},
    "Video": {".mp4", ".mov", ".avi", ".mkv", ".wmv", ".webm"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".apk"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".java", ".c", ".cpp", ".sh"},
}
OTHERS = "Others"


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name
    return OTHERS


def unique_target(target: Path, taken: set) -> Path:
    """같은 이름이 이미 있거나 이번 실행에서 예약됐으면 '이름 (1).확장자' 식으로 바꿉니다."""
    candidate, n = target, 1
    while candidate.exists() or candidate in taken:
        candidate = target.with_name(f"{target.stem} ({n}){target.suffix}")
        n += 1
    return candidate


def plan_moves(folder: Path):
    moves, taken = [], set()
    for f in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if not f.is_file() or f.name.startswith("."):
            continue  # 하위 폴더와 숨김 파일은 건드리지 않음
        dest = unique_target(folder / category_for(f) / f.name, taken)
        taken.add(dest)
        moves.append((f, dest))
    return moves


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="다운로드 폴더를 확장자별로 정리")
    parser.add_argument("folder", nargs="?", default="sample_downloads", help="정리할 폴더 (기본: sample_downloads)")
    parser.add_argument("--apply", action="store_true", help="실제로 파일을 이동 (없으면 미리보기만)")
    args = parser.parse_args()

    folder = Path(args.folder).resolve()
    if not folder.is_dir():
        print(f"폴더를 찾을 수 없습니다: {folder}")
        return 1

    moves = plan_moves(folder)
    if not moves:
        print("정리할 파일이 없습니다.")
        return 0

    mode = "이동" if args.apply else "미리보기 (실제로 옮기지 않음)"
    print(f"[{mode}] {folder}\n")
    for src, dest in moves:
        rel = dest.relative_to(folder)
        renamed = "  ※ 이름 충돌로 변경" if dest.name != src.name else ""
        print(f"  {src.name}  ->  {rel}{renamed}")
        if args.apply:
            dest.parent.mkdir(exist_ok=True)
            shutil.move(str(src), str(dest))

    counts = {}
    for _, dest in moves:
        counts[dest.parent.name] = counts.get(dest.parent.name, 0) + 1
    summary = ", ".join(f"{k} {v}개" for k, v in sorted(counts.items()))
    print(f"\n총 {len(moves)}개 파일: {summary}")
    if not args.apply:
        print("실제로 옮기려면: python organize.py --apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
