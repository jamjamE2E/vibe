"""대구가톨릭대 공지 게시판 첫 페이지 수집 -> notices.csv

대상: 학사공지(수업/학적), 장학공지, 진로·취업공지
- robots.txt 를 먼저 확인하고, 허용된 경로만 수집
- 요청 사이 1초 이상 대기
- 목록에서 잘린 제목('..'으로 끝남)은 상세 페이지에서 전체 제목을 가져옴
- 제목에 '장학', '취업', '마감' 이 있으면 표시
- 수집이 끝나면 report.py 로 오늘 기준 주간 리포트(report_YYYY-MM-DD.html)를 자동 생성
- 실패하면(사이트 접속 실패, 결과 0건, 저장 실패, 리포트 생성 실패) .env 의 WEBHOOK_URL 로 오류 알림
- 성공·실패를 run_log.txt 에 한 줄씩 기록
"""
import csv
import html
import json
import os
import re
import sys
import time
import urllib.request
import urllib.robotparser
from datetime import date
from urllib.parse import urljoin

BASE = "https://www.cu.ac.kr"
BOARDS = {
    "학사공지": "/plaza/notice/lesson",
    "장학공지": "/plaza/notice/scholarship",
    "진로취업공지": "/plaza/notice/program",
}
USER_AGENT = "Mozilla/5.0 (compatible; study-collector/1.0)"
DELAY = 1.5  # 요청 사이 대기(초)
KEYWORDS = ["장학", "취업", "마감"]
OUT_FILE = "notices.csv"
FIELDS = ["게시판", "구분", "제목", "날짜", "링크", "키워드", "제목보완"]
ENV_FILE = ".env"          # WEBHOOK_URL=... (git에 올리지 않음)
LOG_FILE = "run_log.txt"   # 실행 기록

_last_request = 0.0


class CollectError(Exception):
    """수집은 됐지만 결과가 이상한 경우(예: 0건)."""


def log(message):
    """run_log.txt 에 '시각 내용' 한 줄을 덧붙이고 화면에도 출력."""
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def webhook_url():
    """환경변수 WEBHOOK_URL, 없으면 .env 파일에서 읽음."""
    if os.environ.get("WEBHOOK_URL"):
        return os.environ["WEBHOOK_URL"].strip()
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, encoding="utf-8-sig") as f:
            for line in f:
                key, _, value = line.partition("=")
                if key.strip() == "WEBHOOK_URL":
                    return value.strip().strip('"').strip("'")
    return None


def notify_failure(stage, error):
    """오류 알림을 웹훅으로 보냄. 메시지에는 단계와 오류 종류만 넣고 웹훅 주소·개인 경로는 넣지 않는다."""
    text = (f"[대학 공지 수집 실패] {stage}\n"
            f"오류: {type(error).__name__}: {error}\n"
            f"시각: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    url = webhook_url()
    if not url:
        log("알림 생략: .env 에 WEBHOOK_URL 이 없음")
        return
    # Discord 는 content, Slack 은 text 를 읽으므로 둘 다 넣는다
    body = json.dumps({"content": text, "text": text}).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json", "User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            log(f"오류 알림 보냄 (응답 {resp.status})")
    except Exception as e:  # 알림이 실패해도 주소는 기록하지 않음
        log(f"오류 알림 전송 실패: {type(e).__name__}")


def fetch(url):
    """모든 요청은 여기를 거치며, 직전 요청과 DELAY 초 이상 간격을 둔다."""
    global _last_request
    wait = DELAY - (time.time() - _last_request)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read().decode("utf-8", errors="replace")
    finally:
        _last_request = time.time()


def load_robots():
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(fetch(BASE + "/robots.txt").splitlines())
    return rp


def clean(text):
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_list(page, board):
    tbody = re.search(r"<tbody>(.*?)</tbody>", page, re.S)
    if not tbody:
        return []
    rows = []
    for tr in re.findall(r"<tr>(.*?)</tr>", tbody.group(1), re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        link = re.search(r"<a href='([^']*mode=view[^']*)'", tr)
        if len(tds) < 5 or not link:
            continue
        rows.append({
            "게시판": board,
            "구분": "고정공지" if clean(tds[0]) == "공지" else "일반",
            "제목": clean(tds[1]),
            "날짜": clean(tds[4]),
            "링크": urljoin(BASE, html.unescape(link.group(1))),
            "키워드": "",
            "제목보완": "",
        })
    return rows


def full_title(url):
    page = fetch(url)
    m = re.search(r'<meta property="og:title"\s+content="([^"]*)"', page)
    return html.unescape(m.group(1)).strip() if m else None


def collect(step):
    """수집 전체. step["이름"] 에 지금 하고 있는 단계를 적어 두면, 실패 시 그 단계로 알린다."""
    step["이름"] = "사이트 접속 실패"
    rp = load_robots()
    rows = []
    for board, path in BOARDS.items():
        if not rp.can_fetch(USER_AGENT, BASE + path):
            print(f"[{board}] robots.txt 가 수집을 허용하지 않아 건너뜁니다.")
            continue
        found = parse_list(fetch(BASE + path), board)  # 첫 페이지만
        print(f"[{board}] robots.txt 허용, {len(found)}건")
        rows.extend(found)

    step["이름"] = "결과 0건"
    if not rows:
        raise CollectError("목록에서 공지를 하나도 찾지 못함 (페이지 구조가 바뀌었을 수 있음)")

    step["이름"] = "사이트 접속 실패 (상세 페이지)"
    truncated = [r for r in rows if r["제목"].endswith("..")]
    print(f"잘린 제목 {len(truncated)}건: 상세 페이지에서 전체 제목을 가져옵니다...")
    for r in truncated:
        if not rp.can_fetch(USER_AGENT, r["링크"]):
            continue
        title = full_title(r["링크"])
        if title:
            r["제목"] = title
            r["제목보완"] = "Y"

    for r in rows:
        r["키워드"] = ",".join(k for k in KEYWORDS if k in r["제목"])

    step["이름"] = "저장 실패"
    with open(OUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n수집 건수: {len(rows)}건 -> {OUT_FILE} (전체 제목 보완 {sum(r['제목보완'] == 'Y' for r in rows)}건)")
    print("키워드별 건수:")
    for k in KEYWORDS:
        print(f"  '{k}': {sum(k in r['키워드'] for r in rows)}건")
    print("게시판별 키워드 건수:")
    for board in BOARDS:
        part = [r for r in rows if r["게시판"] == board]
        counts = ", ".join(f"{k} {sum(k in r['키워드'] for r in part)}" for k in KEYWORDS)
        print(f"  {board} ({len(part)}건): {counts}")

    # 수집이 끝나면 오늘 기준 주간 리포트를 이어서 만든다
    step["이름"] = "리포트 생성 실패"
    print("\n리포트 생성:")
    import report
    report.build(date.today())
    return len(rows)


def main():
    step = {"이름": "시작"}
    try:
        count = collect(step)
    except Exception as e:
        log(f"실패 [{step['이름']}] {type(e).__name__}: {e}")
        notify_failure(step["이름"], e)
        sys.exit(1)  # 작업 스케줄러에도 실패(1)로 남김
    log(f"성공: {count}건 수집, 리포트 생성")


if __name__ == "__main__":
    main()
