"""폴더 안 사진 이름을 '촬영날짜_순번' 형식(예: 20261217_001.jpg)으로 바꿉니다.

촬영 날짜는 EXIF(DateTimeOriginal)에서 읽고, 없으면 파일 수정 날짜를 씁니다.
순번은 날짜별로 촬영 시각 순서대로 001부터 매깁니다.
기본은 미리보기이며, 실제로 바꾸려면 --apply 를 붙이세요.

    python rename_photos.py 사진                # 미리보기
    python rename_photos.py 사진 --apply        # 실제 변경
"""

import argparse
import sys
import uuid
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from PIL import Image

PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp", ".tif", ".tiff", ".bmp", ".gif"}
EXIF_IFD = 0x8769
DATETIME_ORIGINAL = 36867
DATETIME = 306


def taken_at(path: Path):
    """(촬영 시각, 출처)를 돌려줍니다. 출처는 'EXIF' 또는 '수정일'."""
    try:
        with Image.open(path) as img:
            exif = img.getexif()
            raw = exif.get_ifd(EXIF_IFD).get(DATETIME_ORIGINAL) or exif.get(DATETIME)
            if raw:
                return datetime.strptime(str(raw).strip("\x00 "), "%Y:%m:%d %H:%M:%S"), "EXIF"
    except Exception:
        pass  # 이미지로 열 수 없거나 EXIF가 깨진 경우
    return datetime.fromtimestamp(path.stat().st_mtime), "수정일"


def plan(folder: Path):
    photos = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in PHOTO_EXTS]
    info = [(p, *taken_at(p)) for p in photos]
    info.sort(key=lambda x: (x[1], x[0].name.lower()))

    seq = defaultdict(int)
    moves = []
    for path, when, source in info:
        day = when.strftime("%Y%m%d")
        seq[day] += 1
        new_name = f"{day}_{seq[day]:03d}{path.suffix.lower()}"
        moves.append((path, folder / new_name, when, source))
    return moves


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="사진 이름을 촬영날짜_순번으로 변경")
    parser.add_argument("folder", help="사진 폴더")
    parser.add_argument("--apply", action="store_true", help="실제로 이름 변경 (없으면 미리보기만)")
    args = parser.parse_args()

    folder = Path(args.folder).resolve()
    if not folder.is_dir():
        print(f"폴더를 찾을 수 없습니다: {folder}")
        return 1

    moves = plan(folder)
    if not moves:
        print("사진 파일이 없습니다.")
        return 0

    planned_names = {dest.name.lower() for _, dest, _, _ in moves}
    sources = {src.name.lower() for src, _, _, _ in moves}
    clash = [n for n in planned_names if (folder / n).exists() and n not in sources]
    if clash:
        print("이미 같은 이름의 다른 파일이 있어 중단합니다:", ", ".join(sorted(clash)))
        return 1

    mode = "변경" if args.apply else "미리보기 (실제로 바꾸지 않음)"
    print(f"[{mode}] {folder}\n")
    for src, dest, when, source in moves:
        same = "  (그대로)" if src.name == dest.name else ""
        print(f"  {src.name}  ->  {dest.name}   [{when:%Y-%m-%d %H:%M}, {source}]{same}")

    if args.apply:
        # 서로 이름이 겹치지 않도록 임시 이름을 거쳐 두 단계로 바꿉니다.
        temps = []
        for src, dest, _, _ in moves:
            if src.name == dest.name:
                continue
            tmp = src.with_name(f".tmp_{uuid.uuid4().hex}{src.suffix}")
            src.rename(tmp)
            temps.append((tmp, dest))
        for tmp, dest in temps:
            tmp.rename(dest)

    fallback = sum(1 for *_, s in moves if s == "수정일")
    print(f"\n총 {len(moves)}개 사진" + (f" (EXIF 없음 → 수정일 사용: {fallback}개)" if fallback else ""))
    if not args.apply:
        print(f"실제로 바꾸려면: python rename_photos.py \"{args.folder}\" --apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
