"""다운로드 폴더의 파일을 아래 '정리 규칙 표'에 따라 하위 폴더로 옮깁니다.

기본은 미리보기(dry-run)이고, 실제로 옮기려면 --apply 를 붙이세요.

    python organize.py                     # sample_downloads 미리보기
    python organize.py --apply             # 실제 이동
    python organize.py 다른폴더 --apply      # 다른 폴더 대상
"""

import argparse
import filecmp
import re
import shutil
import sys
from pathlib import Path

# ──────────────────────────────────────────────────────────────
# 정리 규칙 표: 여기만 고치면 됩니다.
#   폴더 이름          확장자 (소문자, 점 포함)
# ──────────────────────────────────────────────────────────────
RULES = {
    "문서":         [".pdf", ".doc", ".docx", ".hwp", ".hwpx", ".rtf"],
    "메모":         [".txt", ".md"],
    "스프레드시트": [".xls", ".xlsx", ".csv"],
    "발표자료":     [".ppt", ".pptx", ".key"],
    "이미지":       [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".svg"],
    "오디오":       [".mp3", ".m4a", ".wav", ".flac", ".aac"],
    "동영상":       [".mp4", ".mov", ".avi", ".mkv", ".wmv"],
    "압축파일":     [".zip", ".rar", ".7z", ".tar", ".gz"],
    "설치파일":     [".exe", ".msi", ".dmg", ".pkg", ".apk"],
    "코드":         [".py", ".js", ".html", ".css", ".json"],
}
OTHERS = "기타"                                     # 표에 없는 확장자, 확장자 없는 파일
SKIP = [".crdownload", ".part", ".tmp", ".download"]  # 받는 중인 파일: 옮기지 않음
DUPLICATES = "중복"  # '이름(1).확장자'인데 원본 '이름.확장자'와 내용까지 같은 파일
# ──────────────────────────────────────────────────────────────

EXT_TO_FOLDER = {ext: folder for folder, exts in RULES.items() for ext in exts}
COPY_SUFFIX = re.compile(r"^(?P<base>.+?)\s?\(\d+\)$")


def duplicate_of(path: Path):
    """다시 받은 사본이면 같은 폴더의 원본 파일을, 아니면 None을 돌려줍니다."""
    m = COPY_SUFFIX.match(path.stem)
    if not m:
        return None
    original = path.with_name(m["base"] + path.suffix)
    if original.is_file() and filecmp.cmp(original, path, shallow=False):
        return original
    return None


def category_for(path: Path):
    """옮길 폴더 이름을 돌려줍니다. 건너뛸 파일이면 None."""
    ext = path.suffix.lower()
    if ext in SKIP:
        return None
    if duplicate_of(path):
        return DUPLICATES
    return EXT_TO_FOLDER.get(ext, OTHERS)


def unique_target(target: Path, taken: set) -> Path:
    """같은 이름이 이미 있거나 이번 실행에서 예약됐으면 '이름 (1).확장자' 식으로 바꿉니다."""
    candidate, n = target, 1
    while candidate.exists() or candidate in taken:
        candidate = target.with_name(f"{target.stem} ({n}){target.suffix}")
        n += 1
    return candidate


def plan_moves(folder: Path):
    moves, skipped, taken = [], [], set()
    for f in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if not f.is_file() or f.name.startswith("."):
            continue  # 하위 폴더와 숨김 파일은 건드리지 않음
        cat = category_for(f)
        if cat is None:
            skipped.append(f)
            continue
        dest = unique_target(folder / cat / f.name, taken)
        taken.add(dest)
        moves.append((f, dest))
    return moves, skipped


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    default = Path(__file__).resolve().parent / "sample_downloads"
    parser = argparse.ArgumentParser(description="다운로드 폴더를 규칙 표대로 정리")
    parser.add_argument("folder", nargs="?", default=str(default), help="정리할 폴더 (기본: sample_downloads)")
    parser.add_argument("--apply", action="store_true", help="실제로 파일을 이동 (없으면 미리보기만)")
    args = parser.parse_args()

    folder = Path(args.folder).resolve()
    if not folder.is_dir():
        print(f"폴더를 찾을 수 없습니다: {folder}")
        return 1

    moves, skipped = plan_moves(folder)
    if not moves and not skipped:
        print("정리할 파일이 없습니다.")
        return 0

    mode = "이동" if args.apply else "미리보기 (실제로 옮기지 않음)"
    print(f"[{mode}] {folder}")

    by_folder = {}
    for src, dest in moves:
        by_folder.setdefault(dest.parent.name, []).append((src, dest))
    order = list(RULES) + [OTHERS, DUPLICATES]
    for name in sorted(by_folder, key=order.index):
        items = by_folder[name]
        print(f"\n{name}/  ({len(items)}개)")
        for src, dest in items:
            note = f"  → {dest.name} (이름 겹침)" if dest.name != src.name else ""
            if name == DUPLICATES:
                note += f"  (= {duplicate_of(src).name})"
            print(f"    {src.name}{note}")

    if skipped:
        print(f"\n건너뜀  ({len(skipped)}개, 받는 중인 파일)")
        for f in skipped:
            print(f"    {f.name}")

    if args.apply:
        for src, dest in moves:
            dest.parent.mkdir(exist_ok=True)
            shutil.move(str(src), str(dest))

    print(f"\n총 {len(moves)}개 이동" + (f", {len(skipped)}개 건너뜀" if skipped else ""))
    if not args.apply:
        print("실제로 옮기려면: python organize.py --apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
