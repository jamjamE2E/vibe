#! python3.12
"""업무 자동화 도구 — 오늘 만든 기능을 메뉴 하나로 묶었습니다.

실행:  tool.py 더블클릭, 또는 터미널에서 python tool.py

번호를 고르면 그 기능을 '미리보기'로 먼저 실행해 결과를 보여 주고,
확인(y)을 받은 뒤에만 실제로 파일을 만들거나 옮깁니다.
"""

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent

# ─────────────────────────────────────────────────────────────────────
# 기능 목록. 새 기능은 여기에 한 덩어리 추가하면 메뉴에 나타납니다.
#   script   : 실행할 스크립트 (HOME 기준 경로)
#   preview  : 미리보기 때 붙일 옵션
#   run      : 실제 실행 때 붙일 옵션
#   ask_path : 폴더를 물어볼 때 (질문, 기본값) — 없으면 묻지 않음
#   outputs  : 실행 전에 '다른 프로그램에서 열려 있는지' 확인할 파일 (HOME 기준, * 가능)
# ─────────────────────────────────────────────────────────────────────
FEATURES = [
    {
        "group": "파일 정리",
        "name": "다운로드 폴더 정리",
        "what": "폴더 안 파일을 확장자별 하위 폴더(문서, 이미지, 중복 …)로 옮깁니다.",
        "input": "연습1_파일정리/sample_downloads (다른 폴더도 가능)",
        "output": "같은 폴더 안의 하위 폴더들",
        "script": "연습1_파일정리/organize.py",
        "preview": [],
        "run": ["--apply"],
        "ask_path": ("정리할 폴더", HOME / "연습1_파일정리" / "sample_downloads"),
    },
    {
        "group": "파일 정리",
        "name": "사진 이름 바꾸기 (촬영날짜_순번)",
        "what": "사진 이름을 20260715_001.jpg 처럼 촬영 날짜와 순번으로 바꿉니다.",
        "input": "사진 폴더 (촬영 날짜가 없으면 파일 수정 날짜 사용)",
        "output": "같은 폴더 (이름만 바뀜)",
        "script": "rename_photos.py",
        "preview": [],
        "run": ["--apply"],
        "ask_path": ("사진 폴더", HOME / "사진"),
    },
    {
        "group": "엑셀",
        "name": "신청서 취합 → 참가자명단.xlsx",
        "what": "신청서 엑셀 20개를 합치고, 중복 신청은 한 번만 남깁니다. 학과별 인원 차트 포함.",
        "input": "연습2_신청서취합/신청서/*.xlsx",
        "output": "연습2_신청서취합/참가자명단.xlsx",
        "script": "연습2_신청서취합/merge.py",
        "outputs": ["연습2_신청서취합/참가자명단.xlsx"],
        "preview": ["--preview"],
        "run": [],
    },
    {
        "group": "엑셀",
        "name": "공유용 사본 만들기 (이름·연락처 가림)",
        "what": "홍길동 → 홍*동, 010-1234-5678 → 010-****-5678 로 가린 사본을 만듭니다. 원본은 그대로.",
        "input": "연습2_신청서취합/참가자명단.xlsx",
        "output": "연습2_신청서취합/참가자명단_공유용.xlsx",
        "script": "연습2_신청서취합/mask.py",
        "outputs": ["연습2_신청서취합/참가자명단_공유용.xlsx"],
        "preview": ["--preview"],
        "run": [],
    },
    {
        "group": "문서",
        "name": "수료증 만들기 + 발급대장",
        "what": "템플릿에 명단 값을 채워 사람마다 수료증(수료번호 포함)을 만들고 발급대장을 남깁니다.",
        "input": "연습3_문서생성/참가자명단_백업.xlsx, templates/수료증_번호_템플릿.docx",
        "output": "연습3_문서생성/output/수료증/*.docx, output/발급대장.xlsx",
        "script": "연습3_문서생성/make_docs.py",
        "outputs": ["연습3_문서생성/output/발급대장.xlsx", "연습3_문서생성/output/수료증/*.docx"],
        "preview": ["--preview"],
        "run": [],
    },
    {
        "group": "문서",
        "name": "수료증 PDF로 합치기",
        "what": "수료증을 PDF로 바꾼 뒤 이름순으로 한 파일로 합칩니다. (Word 필요)",
        "input": "연습3_문서생성/output/수료증/",
        "output": "연습3_문서생성/output/수료증_전체.pdf",
        "script": "연습3_문서생성/merge_pdfs.py",
        "outputs": ["연습3_문서생성/output/수료증_전체.pdf", "연습3_문서생성/output/수료증/*.pdf"],
        "preview": ["--preview"],
        "run": [],
    },
    {
        "group": "PDF",
        "name": "장학금 공고 표 → 엑셀",
        "what": "PDF의 '신청 자격' 표를 엑셀로 옮기고, 원본과 행 수·내용이 같은지 확인합니다.",
        "input": "연습4_PDF처리/장학금_공고.pdf",
        "output": "연습4_PDF처리/output/장학금_신청자격.xlsx",
        "script": "연습4_PDF처리/pdf_table_to_excel.py",
        "outputs": ["연습4_PDF처리/output/장학금_신청자격.xlsx"],
        "preview": ["--preview"],
        "run": [],
    },
    {
        "group": "PDF",
        "name": "학과안내 PDF 장별로 나누기",
        "what": "목차를 기준으로 장마다 따로 PDF를 저장합니다. (표지·목차 쪽 제외)",
        "input": "연습4_PDF처리/학과안내.pdf",
        "output": "연습4_PDF처리/output/학과안내_장별/",
        "script": "연습4_PDF처리/split_chapters.py",
        "outputs": ["연습4_PDF처리/output/학과안내_장별/*.pdf"],
        "preview": ["--preview"],
        "run": [],
    },
]

NEEDED = {"openpyxl": "openpyxl", "docx": "python-docx", "pdfplumber": "pdfplumber",
          "pypdf": "pypdf", "PIL": "pillow"}

LINE = "─" * 60

WELCOME = f"""
{LINE}
  업무 자동화 도구
{LINE}
  사용법
   1. 아래 목록에서 하고 싶은 일의 번호를 입력하고 Enter.
   2. 먼저 '미리보기'가 나옵니다. 이때는 아무 파일도 바뀌지 않아요.
   3. 결과가 괜찮으면 y, 아니면 n (또는 그냥 Enter) 을 누르세요.
      y 를 눌렀을 때만 실제로 파일이 만들어지거나 옮겨집니다.
  ? 를 입력하면 각 기능 설명을, 0 을 입력하면 종료합니다.
{LINE}"""


def check_packages():
    missing = [pip for mod, pip in NEEDED.items() if importlib.util.find_spec(mod) is None]
    if missing:
        print(f"\n[!] 지금 Python({sys.version.split()[0]})에 필요한 라이브러리가 없습니다:", ", ".join(missing))
        print("    아래 명령을 한 번 실행한 뒤 다시 시작하세요.")
        print(f'    "{sys.executable}" -m pip install {" ".join(missing)}\n')
        return False
    return True


def show_menu():
    group = None
    for i, f in enumerate(FEATURES, 1):
        if f["group"] != group:
            group = f["group"]
            print(f"\n  [{group}]")
        print(f"   {i}. {f['name']}")
    print("\n   ?. 기능 설명 보기")
    print("   0. 종료")


def show_help():
    print(f"\n{LINE}\n  기능 설명\n{LINE}")
    for i, f in enumerate(FEATURES, 1):
        print(f"\n  {i}. {f['name']}")
        print(f"     하는 일 : {f['what']}")
        print(f"     읽는 것 : {f['input']}")
        print(f"     만드는 것: {f['output']}")
    print()


def run_script(feature, extra, target):
    script = HOME / feature["script"]
    cmd = [sys.executable, str(script), *([str(target)] if target else []), *extra]
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    sys.stdout.flush()
    return subprocess.run(cmd, cwd=script.parent, env=env).returncode


def locked_files(feature):
    """엑셀·Word 등에서 열려 있어 덮어쓸 수 없는 결과 파일 목록."""
    locked = []
    for pattern in feature.get("outputs", []):
        for path in HOME.glob(pattern):
            try:
                with open(path, "r+b"):
                    pass
            except PermissionError:
                locked.append(path)
    return locked


def yes(prompt):
    return input(prompt).strip().lower() in ("y", "yes", "예", "ㅛ")


def ask_folder(feature):
    if "ask_path" not in feature:
        return None
    question, default = feature["ask_path"]
    raw = input(f"\n{question}를 입력하세요 (그냥 Enter = {default})\n> ").strip().strip('"')
    folder = Path(raw) if raw else default
    if not folder.is_dir():
        print(f"\n[!] 폴더를 찾을 수 없습니다: {folder}")
        return False
    return folder


def run_feature(feature):
    print(f"\n{LINE}\n  {feature['name']}\n{LINE}")
    print(f"  하는 일 : {feature['what']}")
    print(f"  읽는 것 : {feature['input']}")
    print(f"  만드는 것: {feature['output']}")

    target = ask_folder(feature)
    if target is False:
        return

    print(f"\n▶ 미리보기 (아직 아무것도 바뀌지 않습니다)\n{LINE}")
    if run_script(feature, feature["preview"], target) != 0:
        print(f"{LINE}\n[!] 미리보기 중 문제가 생겨 멈췄습니다. 위 메시지를 확인하세요.")
        return
    print(LINE)

    if not yes("\n위 내용대로 실제로 실행할까요? (y = 실행 / n 또는 Enter = 취소) > "):
        print("취소했습니다. 아무것도 바뀌지 않았습니다.")
        return

    while locked := locked_files(feature):
        print("\n[!] 아래 파일이 다른 프로그램(엑셀·Word·PDF 뷰어 등)에서 열려 있어 덮어쓸 수 없습니다.")
        for path in locked[:5]:
            print(f"    {path.relative_to(HOME)}")
        if len(locked) > 5:
            print(f"    … 외 {len(locked) - 5}개")
        if not yes("    파일을 닫은 뒤 y 를 누르면 다시 확인합니다. (n = 취소) > "):
            print("취소했습니다. 아무것도 바뀌지 않았습니다.")
            return

    print(f"\n▶ 실행\n{LINE}")
    code = run_script(feature, feature["run"], target)
    print(LINE)
    if code == 0:
        print("완료했습니다.")
    else:
        print("[!] 실행 중 문제가 생겼습니다. 위 메시지를 확인하세요.")
        print("    'Permission denied' 가 보이면 결과 파일이 열려 있는 것이니 닫고 다시 실행하세요.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    print(WELCOME)
    if not check_packages():
        return 1

    while True:
        show_menu()
        choice = input("\n번호를 고르세요 > ").strip()
        if choice == "0":
            print("종료합니다.")
            return 0
        if choice == "?":
            show_help()
            continue
        if choice.isdigit() and 1 <= int(choice) <= len(FEATURES):
            run_feature(FEATURES[int(choice) - 1])
            input("\nEnter 를 누르면 메뉴로 돌아갑니다…")
        else:
            print(f"\n'{choice}' 는 없는 번호입니다. 1~{len(FEATURES)}, ?, 0 중에서 골라 주세요.")


def pause_before_close():
    """더블클릭으로 연 창이 메시지를 읽기 전에 닫히지 않게 잠시 멈춤."""
    try:
        input("\nEnter 를 누르면 창을 닫습니다…")
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    try:
        code = main()
    except (KeyboardInterrupt, EOFError):
        print("\n종료합니다.")
        code = 0
    except Exception:
        import traceback
        traceback.print_exc()
        print("\n[!] 예상하지 못한 오류로 멈췄습니다. 위 메시지를 확인하세요.")
        code = 1
    if code:
        pause_before_close()
    sys.exit(code)
