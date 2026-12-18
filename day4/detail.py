"""최근 공지 5개의 상세 페이지 본문을 읽어 한 줄 요약 -> notices_detail.csv

- notices.csv(collect.py 결과)에서 날짜가 가장 최근인 공지 5개를 고름
- robots.txt 확인, 요청 사이 1초 이상 대기 (collect.fetch 사용, 1.5초)
- 본문 위치: <div class="view_content"> 안의 <div class="se-contents">
  (그 앞 <div class="view_info"> 는 제목·작성일·작성자, 뒤 <div class="board_menu"> 는 목록 버튼)
- 본문에서 '대상', '기한'에 해당하는 줄을 찾아 "대상: … / 기한: …" 한 줄로 정리
"""
import csv
import html
import re

import collect

COUNT = 5
IN_FILE = "notices.csv"
OUT_FILE = "notices_detail.csv"
FIELDS = ["제목", "날짜", "링크", "한 줄 요약"]


def body_lines(page):
    """상세 페이지 HTML에서 본문(view_content)만 꺼내 줄 단위 텍스트로."""
    m = re.search(r'<div class="view_content">(.*?)<div class="board_menu', page, re.S)
    if not m:
        return []
    text = re.sub(r"<br\s*/?>|</p>|</li>|</div>", "\n", m.group(1))
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\xa0", " ")
    lines = (re.sub(r"[ \t\u200b]+", " ", l).strip() for l in text.splitlines())
    return [l for l in lines if l]


def strip_mark(line):
    """줄 앞의 기호(■ ◎ ㅇ - ※ 등)를 떼어냄."""
    return re.sub(r"^[\s■◎○●ㅇ\-※★·•]+", "", line).strip()


def find_value(lines, labels):
    """'라벨: 값' 형태면 값을, 라벨만 있는 제목 줄이면 다음 줄을 돌려줌."""
    pat = "|".join(labels)
    for i, raw in enumerate(lines):
        line = strip_mark(raw)
        # 라벨 앞 수식어(예: '상장 수령 기한')는 최대 3단어까지 허용하고 값 앞에 붙임
        m = re.match(rf"((?:\S+\s){{0,3}}?)(?:{pat})\s*[:：]\s*(.+)", line)
        if m:
            prefix = m.group(1).strip()
            prefix = "" if prefix in ("ㅇ", "") else prefix + " "
            return prefix + m.group(2).strip()
        if re.fullmatch(rf"\S*(?:{pat})", line) and i + 1 < len(lines):
            nxt = [strip_mark(l) for l in lines[i + 1:i + 3] if re.match(r"^\s*[-①②③]", l)]
            return ", ".join(nxt) if nxt else strip_mark(lines[i + 1])
    return None


def summarize(lines):
    target = find_value(lines, ["모집대상", "운영대상", "대상"])
    if not target:
        # '대상:' 줄이 없으면 본문이 부르는 사람(예: '수상자께서는')을 대상으로
        m = re.search(r"(\S+?)(?:께서는|께서)\s", " ".join(lines))
        target = m.group(1) if m else None
    if target:
        target = re.sub(r"!|총\s|대구가톨릭대학교\s", "", target).strip()
    people = find_value(lines, ["모집인원"])
    if target and people and not re.search(r"\d+\s*명", target):
        target += f" {people}"

    deadline = find_value(lines, ["기한", "마감", "모집기간", "신청기간", "접수기간"])
    if not deadline:
        when = find_value(lines, ["일시", "운영일정", "교육일정"])
        first_come = any("선착순" in l for l in lines)
        if first_come:
            deadline = "선착순 마감" + (f" (일시 {when})" if when else "")
        elif when:
            deadline = f"없음 (일시 {when})"

    return f"대상: {target or '본문에 없음'} / 기한: {deadline or '없음'}"


def main():
    with open(IN_FILE, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: r["날짜"], reverse=True)

    rp = collect.load_robots()
    out = []
    for r in rows[:COUNT]:
        if not rp.can_fetch(collect.USER_AGENT, r["링크"]):
            print(f"robots.txt 가 허용하지 않아 건너뜀: {r['제목']}")
            continue
        lines = body_lines(collect.fetch(r["링크"]))
        summary = summarize(lines) if lines else "본문 글자 없음 (이미지·첨부파일만 있음)"
        out.append({"제목": r["제목"], "날짜": r["날짜"], "링크": r["링크"], "한 줄 요약": summary})
        print(f"{r['날짜']} {r['제목'][:30]}\n    {summary}")

    with open(OUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out)
    print(f"\n{len(out)}건 -> {OUT_FILE}")


if __name__ == "__main__":
    main()
