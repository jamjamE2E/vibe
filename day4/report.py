"""notices.csv -> report_YYYY-MM-DD.html : 주간 공지 리포트

사용법
  python report.py              오늘 기준 (이번 주 월요일 ~ 오늘)
  python report.py 2026-12-13   그 날짜 기준 (그 주 월요일 ~ 그 날짜)
- 파일 이름에 기준일이 붙어 다른 날짜의 리포트를 덮어쓰지 않는다
- 공지가 없는 주는 안내 문구를 보여 준다
- collect.py 가 끝나면 오늘 기준으로 자동 실행된다
- 색은 CLAUDE.md 규칙: 배경 흰색, 글자 #1E2235, 강조 #E2603F 한 가지
- 외부 라이브러리 없이 차트를 SVG로 직접 그린다
"""
import csv
import html
import os
import sys
from collections import Counter
from datetime import date, datetime, timedelta

CSV_FILE = "notices.csv"
OUT_PATTERN = "report_{}.html"  # {} = 기준일
KEYWORDS = ["장학", "취업", "마감"]
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]
SOURCE = "대구가톨릭대학교 홈페이지 공지 게시판(학사공지·장학공지·진로취업공지) 첫 페이지"
SOURCE_URL = "https://www.cu.ac.kr/plaza/notice/lesson"

NAVY = "#1E2235"
ORANGE = "#E2603F"
MUTED = "#6B6F80"
GRID = "#E6E7EC"
BAR = "#8A8FA3"  # 강조하지 않는 막대: 남색을 옅게


def esc(s):
    return html.escape(str(s))


# 상세 목록 필터: 검색어가 제목에 있고, 고른 키워드가 있는 행만 보이게 (f-string 밖에 두어 중괄호 그대로)
FILTER_SCRIPT = """
(() => {
  const q = document.getElementById("q");
  const buttons = document.querySelectorAll(".filters button[data-kw]");
  const rows = document.querySelectorAll("tbody tr[data-title]");
  const noMatch = document.getElementById("no-match");
  const shown = document.getElementById("shown");
  let kw = "";  // 고른 키워드 ("" = 전체)

  function apply() {
    const word = q.value.trim().toLowerCase();
    let n = 0;
    rows.forEach((tr) => {
      const okWord = !word || tr.dataset.title.toLowerCase().includes(word);
      const okKw = !kw || tr.dataset.kw.split(",").includes(kw);
      tr.hidden = !(okWord && okKw);
      if (!tr.hidden) n += 1;
    });
    noMatch.hidden = n > 0;
    shown.textContent = n + "건 표시";
  }

  q.addEventListener("input", apply);  // 글자를 칠 때마다 바로 거름
  buttons.forEach((b) => b.addEventListener("click", () => {
    kw = kw === b.dataset.kw ? "" : b.dataset.kw;  // 같은 버튼을 다시 누르면 해제
    buttons.forEach((x) => x.setAttribute("aria-pressed", x.dataset.kw === kw));
    apply();
  }));
})();
"""


def load(base):
    monday = base - timedelta(days=base.weekday())
    with open(CSV_FILE, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    week = []
    for r in rows:
        r["date"] = datetime.strptime(r["날짜"], "%Y/%m/%d").date()
        if monday <= r["date"] <= base:
            week.append(r)
    week.sort(key=lambda r: (r["date"], r["게시판"]), reverse=True)
    return rows, week, monday


def line_chart(days, counts):
    W, H, L, R, T, B = 640, 260, 40, 20, 28, 36
    pw, ph = W - L - R, H - T - B
    pad = 36  # 첫/끝 점과 라벨이 축·가장자리에 붙지 않게
    top = max(max(counts), 1)
    step = (pw - 2 * pad) / max(len(days) - 1, 1)
    xs = [L + pad + i * step for i in range(len(days))]
    ys = [T + ph - c / top * ph for c in counts]
    peak = counts.index(max(counts))
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="요일별 공지 수 선 그래프">']
    for v in range(top + 1):
        y = T + ph - v / top * ph
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/>')
        out.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end" class="ax">{v}</text>')
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{NAVY}" stroke-width="2" stroke-linejoin="round"/>')
    for i, (d, c) in enumerate(zip(days, counts)):
        color = ORANGE if i == peak and c > 0 else NAVY
        label = f"{d.month}/{d.day}({WEEKDAYS[d.weekday()]})"
        out.append(f'<text x="{xs[i]:.1f}" y="{H - 12}" text-anchor="middle" class="ax">{label}</text>')
        out.append(
            f'<g class="pt"><title>{label} 공지 {c}건</title>'
            f'<circle cx="{xs[i]:.1f}" cy="{ys[i]:.1f}" r="14" fill="transparent"/>'
            f'<circle cx="{xs[i]:.1f}" cy="{ys[i]:.1f}" r="5" fill="{color}" stroke="#fff" stroke-width="2"/></g>'
        )
    if counts[peak] > 0:
        out.append(f'<text x="{xs[peak]:.1f}" y="{ys[peak] - 12:.1f}" text-anchor="middle" class="lab">{counts[peak]}건</text>')
    out.append("</svg>")
    return "".join(out)


def bar_chart(kw_counts):
    items = sorted(kw_counts.items(), key=lambda kv: -kv[1])
    W, L, R, rowh, barh = 340, 48, 48, 46, 22
    H = rowh * len(items) + 8
    pw = W - L - R
    top = max(max(kw_counts.values()), 1)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="키워드별 공지 수 막대 그래프">']
    for i, (k, c) in enumerate(items):
        y = 8 + i * rowh
        w = c / top * pw
        color = ORANGE if i == 0 and c > 0 else BAR
        out.append(f'<text x="{L - 10}" y="{y + barh / 2 + 5}" text-anchor="end" class="cat">{esc(k)}</text>')
        out.append(f'<line x1="{L}" x2="{L}" y1="{y - 4}" y2="{y + barh + 4}" stroke="{GRID}"/>')
        if c > 0:
            out.append(f'<g class="pt"><title>{esc(k)} {c}건</title>'
                       f'<rect x="{L}" y="{y}" width="{w:.1f}" height="{barh}" rx="4" fill="{color}"/></g>')
        out.append(f'<text x="{L + w + 8:.1f}" y="{y + barh / 2 + 5}" class="lab">{c}건</text>')
    out.append("</svg>")
    return "".join(out)


def coverage_gaps(all_rows, monday):
    """게시판마다 첫 페이지 일반 글의 가장 오래된 날짜보다 이전 주면, 빠진 공지가 있을 수 있다."""
    gaps = []
    for board in sorted({r["게시판"] for r in all_rows}):
        dates = [r["date"] for r in all_rows if r["게시판"] == board and r["구분"] == "일반"]
        if dates and monday < min(dates):
            gaps.append(f"{board}({min(dates).month}/{min(dates).day} 이후만 수집)")
    return gaps


def build(base):
    """기준일(base)이 속한 주의 월요일 ~ 기준일 리포트를 만들고 파일 경로를 돌려준다."""
    all_rows, week, monday = load(base)
    out_file = OUT_PATTERN.format(base.isoformat())
    this_week = monday <= date.today() <= monday + timedelta(days=6)
    wk = "이번 주" if this_week else "이 주"
    gaps = coverage_gaps(all_rows, monday)

    days = [monday + timedelta(days=i) for i in range((base - monday).days + 1)]
    per_day = Counter(r["date"] for r in week)
    day_counts = [per_day[d] for d in days]
    kw_counts = {k: sum(k in r["키워드"] for r in week) for k in KEYWORDS}
    kw_rows = [r for r in week if r["키워드"]]
    peak_day = days[day_counts.index(max(day_counts))]

    # 핵심 숫자와 표/차트가 서로 맞는지 확인
    total = len(week)
    assert sum(day_counts) == total, "요일별 합계와 전체 건수가 다릅니다"
    assert len(kw_rows) <= total and all(kw_counts[k] <= len(kw_rows) for k in KEYWORDS)

    stats = [
        (f"{wk} 공지", f"{total}건", f"{monday.month}/{monday.day} ~ {base.month}/{base.day}"),
        ("키워드 포함 공지", f"{len(kw_rows)}건", "장학·취업·마감 중 하나 이상"),
        ("가장 많은 요일",
         f"{WEEKDAYS[peak_day.weekday()]}요일 {max(day_counts)}건" if total else "없음",
         f"{peak_day.month}/{peak_day.day}" if total else "공지 없음"),
    ]
    stat_html = "".join(
        f'<div class="stat"><div class="sl">{esc(a)}</div><div class="sv">{esc(b)}</div><div class="ss">{esc(c)}</div></div>'
        for a, b, c in stats
    )

    trs = []
    for r in week:
        d = r["date"]
        kw = "".join(f'<span class="tag">{esc(k)}</span>' for k in r["키워드"].split(",") if k)
        trs.append(
            f'<tr{" class=hl" if r["키워드"] else ""} data-title="{esc(r["제목"])}" data-kw="{esc(r["키워드"])}">'
            f'<td class="nw">{d.month}/{d.day}({WEEKDAYS[d.weekday()]})</td>'
            f'<td class="nw">{esc(r["게시판"])}</td><td class="nw">{esc(r["구분"])}</td>'
            f'<td><a href="{esc(r["링크"])}" target="_blank" rel="noopener">{esc(r["제목"])}</a></td><td>{kw}</td></tr>'
        )
    table_rows = "".join(trs) or f'<tr><td colspan="5" class="empty">{wk}에 등록된 공지가 없습니다</td></tr>'

    # 검색창 + 키워드 버튼 (공지가 있을 때만). 인쇄할 때는 CSS가 숨긴다.
    if total:
        kw_buttons = "".join(
            f'<button type="button" data-kw="{esc(k)}" aria-pressed="false">{esc(k)}</button>' for k in KEYWORDS)
        toolbar_html = (
            '<div class="filters">'
            '<input type="search" class="search" id="q" placeholder="제목 검색" aria-label="제목 검색">'
            f'{kw_buttons}<span class="shown" id="shown">{total}건 표시</span></div>')
        table_rows += '<tr id="no-match" hidden><td colspan="5" class="empty">조건에 맞는 공지가 없습니다</td></tr>'
        script_html = f"<script>{FILTER_SCRIPT}</script>"
    else:
        toolbar_html = script_html = ""

    notices = []
    if total == 0:
        notices.append(f"{monday.month}/{monday.day} ~ {base.month}/{base.day}에 등록된 공지가 없습니다. "
                       "다른 날짜로 실행하려면 python report.py 2026-12-18 처럼 기준일을 넣어 주세요.")
    if gaps:
        notices.append("수집 범위 안내: " + ", ".join(gaps) + " 게시판은 첫 페이지만 수집해서 "
                       "이 주의 공지가 일부 빠졌을 수 있습니다.")
    notice_html = "".join(f'<div class="notice">{esc(n)}</div>' for n in notices)

    if total:
        charts_html = (f'<div class="card"><h2>요일별 공지 수</h2>{line_chart(days, day_counts)}</div>'
                       f'<div class="card"><h2>키워드별 공지 수</h2>{bar_chart(kw_counts)}</div>')
    else:
        charts_html = ('<div class="card"><h2>요일별 공지 수</h2><p class="empty">표시할 공지가 없습니다</p></div>'
                       '<div class="card"><h2>키워드별 공지 수</h2><p class="empty">표시할 공지가 없습니다</p></div>')

    collected = datetime.fromtimestamp(os.path.getmtime(CSV_FILE)).strftime("%Y-%m-%d %H:%M")
    generated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    page = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>주간 공지 리포트 ({monday.month}/{monday.day} ~ {base.month}/{base.day})</title>
<style>
  body {{ margin: 0; background: #fff; color: {NAVY};
         font-family: "Pretendard", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif; }}
  main {{ max-width: 960px; margin: 0 auto; padding: 32px 20px 24px; }}
  h1 {{ font-size: 26px; margin: 0 0 4px; }}
  h2 {{ font-size: 17px; margin: 0 0 12px; }}
  .sub {{ color: {MUTED}; margin: 0 0 24px; font-size: 14px; }}
  .stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 28px; }}
  .stat {{ border: 1px solid {GRID}; border-radius: 12px; padding: 16px 18px; }}
  .sl {{ font-size: 13px; color: {MUTED}; }}
  .sv {{ font-size: 30px; font-weight: 700; margin: 6px 0 2px; }}
  .ss {{ font-size: 12px; color: {MUTED}; }}
  .charts {{ display: grid; grid-template-columns: 3fr 2fr; gap: 16px; margin-bottom: 28px; }}
  .card {{ border: 1px solid {GRID}; border-radius: 12px; padding: 16px 18px; }}
  svg {{ width: 100%; height: auto; display: block; }}
  svg text {{ font-family: inherit; }}
  .ax {{ font-size: 12px; fill: {MUTED}; }}
  .cat {{ font-size: 14px; fill: {NAVY}; }}
  .lab {{ font-size: 13px; font-weight: 700; fill: {NAVY}; }}
  .pt {{ cursor: default; }}
  .pt:hover circle:last-child, .pt:hover rect {{ opacity: .8; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ text-align: left; padding: 9px 8px; border-bottom: 1px solid {GRID}; vertical-align: top; }}
  th {{ font-size: 13px; color: {MUTED}; font-weight: 600; }}
  tfoot td {{ font-weight: 700; border-bottom: none; }}
  .nw {{ white-space: nowrap; }}
  a {{ color: {NAVY}; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  tr.hl td:first-child {{ box-shadow: inset 3px 0 0 {ORANGE}; }}
  .tag {{ display: inline-block; white-space: nowrap; font-size: 12px; padding: 2px 8px; border-radius: 999px;
          border: 1px solid {ORANGE}; color: {NAVY}; margin-right: 4px; }}
  .empty {{ color: {MUTED}; text-align: center; padding: 24px 0; }}
  .notice {{ border: 1px solid {ORANGE}; border-radius: 12px; padding: 12px 16px; margin-bottom: 16px; font-size: 14px; }}
  footer {{ margin-top: 28px; padding-top: 14px; border-top: 1px solid {GRID}; font-size: 12px; color: {MUTED}; line-height: 1.7; }}
  footer a {{ color: {MUTED}; }}
  .filters {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0 0 12px; }}
  .search {{ flex: 1 1 220px; font: inherit; font-size: 14px; color: {NAVY}; padding: 8px 12px;
             border: 1px solid {GRID}; border-radius: 8px; }}
  .search:focus {{ outline: 2px solid {NAVY}; outline-offset: -1px; }}
  .filters button {{ font: inherit; font-size: 13px; color: {NAVY}; background: #fff; padding: 6px 14px;
                     border: 1px solid {GRID}; border-radius: 999px; cursor: pointer; }}
  .filters button[aria-pressed="true"] {{ background: {NAVY}; border-color: {NAVY}; color: #fff; }}
  .shown {{ font-size: 13px; color: {MUTED}; margin-left: auto; }}
  @media (max-width: 720px) {{ .stats, .charts {{ grid-template-columns: 1fr; }} }}

  /* ── 인쇄용 (Ctrl+P): A4 세로, 버튼·검색창 숨김, 차트·표가 페이지 중간에서 잘리지 않게 ── */
  @page {{ size: A4 portrait; margin: 14mm 12mm; }}
  @media print {{
    body {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    main {{ max-width: none; padding: 0; }}
    button, input, select, form, .search, .filters, .no-print {{ display: none !important; }}
    h1 {{ font-size: 22px; }}
    .sub {{ margin-bottom: 14px; }}
    /* A4 폭(약 700px)에서는 위의 휴대폰용 한 줄 배치가 걸리므로 화면과 같은 배치로 되돌림 */
    .stats {{ grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 14px; }}
    .charts {{ grid-template-columns: 3fr 2fr; gap: 10px; margin-bottom: 14px; }}
    .stat {{ padding: 10px 14px; }}
    .sv {{ font-size: 24px; }}
    /* 카드·차트는 한 덩어리로: 페이지 끝에 걸리면 통째로 다음 페이지로 */
    .stat, .charts .card, svg, .notice, footer {{ break-inside: avoid; page-break-inside: avoid; }}
    h2 {{ break-after: avoid; page-break-after: avoid; }}
    /* 상세 목록: 표는 길 수 있으니 행 단위로만 나누고, 테두리 상자는 없앰 (잘린 상자가 안 보이게) */
    .list {{ border: none; border-radius: 0; padding: 0; }}
    table {{ font-size: 12px; }}
    th, td {{ padding: 6px 6px; }}
    tr {{ break-inside: avoid; page-break-inside: avoid; }}
    thead {{ display: table-header-group; }}  /* 다음 페이지에도 머리글 반복 */
    tfoot {{ display: table-row-group; }}     /* 합계는 맨 끝에 한 번만 */
    a:hover {{ text-decoration: none; }}
  }}
</style></head>
<body><main>
  <h1>{wk} 공지 리포트</h1>
  <p class="sub">{monday.year}년 {monday.month}월 {monday.day}일(월) ~ {base.month}월 {base.day}일({WEEKDAYS[base.weekday()]}) 등록 공지 · 학사공지·장학공지·진로취업공지</p>

  {notice_html}
  <section class="stats">{stat_html}</section>

  <section class="charts">{charts_html}</section>

  <section class="card list">
    <h2>상세 목록</h2>
    {toolbar_html}
    <table>
      <thead><tr><th>날짜</th><th>게시판</th><th>구분</th><th>제목</th><th>키워드</th></tr></thead>
      <tbody>{table_rows}</tbody>
      <tfoot><tr><td colspan="5">합계 {total}건 (키워드 포함 {len(kw_rows)}건)</td></tr></tfoot>
    </table>
  </section>

  <footer>
    생성 시각: {generated}<br>
    출처: {esc(SOURCE)} (<a href="{SOURCE_URL}">{SOURCE_URL}</a> 외 2개 게시판) · 수집 파일 {CSV_FILE} (수집 {collected}, 전체 {len(all_rows)}건 중 {wk} {total}건)
  </footer>
</main>
{script_html}
</body></html>
"""
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(page)

    print(f"{out_file} 생성: {wk}({monday} ~ {base}) 공지 {total}건")
    if total:
        print("  요일별:", ", ".join(f"{WEEKDAYS[d.weekday()]} {c}" for d, c in zip(days, day_counts)))
        print("  키워드별:", ", ".join(f"{k} {c}" for k, c in kw_counts.items()), f"/ 키워드 포함 {len(kw_rows)}건")
    for n in notices:
        print("  안내:", n)
    return out_file


def main():
    if len(sys.argv) > 1:
        try:
            base = date.fromisoformat(sys.argv[1])
        except ValueError:
            sys.exit(f"날짜 형식이 맞지 않습니다: {sys.argv[1]} (예: python report.py 2026-12-18)")
    else:
        base = date.today()
    if base > date.today():
        sys.exit(f"아직 오지 않은 날짜입니다: {base}")
    build(base)


if __name__ == "__main__":
    main()
