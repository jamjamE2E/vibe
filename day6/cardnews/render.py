"""cards.html의 카드(<section class="card">)를 한 장씩 PNG로 저장한다.

사용법 (day6 폴더에서): python cardnews/render.py cardnews/2026-12-22-AI-에이전트
결과:   같은 폴더에 card01.png ~ card08.png
카드 안 내용이 1080x1080을 넘치면 '넘침' 경고를 출력하고 종료 코드 2를 돌려준다.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

SIZE = 1080
EXPECTED = 8


def main():
    if len(sys.argv) != 2:
        sys.exit("사용법: python cardnews/render.py <작업 폴더>")
    folder = Path(sys.argv[1]).resolve()
    html = folder / "cards.html"
    if not html.exists():
        sys.exit(f"cards.html이 없습니다: {html}")

    for old in folder.glob("card[0-9][0-9].png"):
        old.unlink()  # 지난번 이미지가 섞이지 않게

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": SIZE + 200, "height": SIZE + 200})
        page.goto(html.as_uri())
        page.wait_for_load_state("networkidle")
        page.evaluate("document.fonts.ready")

        cards = page.locator("section.card")
        count = cards.count()
        if count == 0:
            sys.exit('카드를 찾지 못했습니다. <section class="card">로 감싸야 합니다.')

        problems = []
        for i in range(count):
            card = cards.nth(i)
            info = card.evaluate(
                """el => {
                    const r = el.getBoundingClientRect();
                    // 카드 밖으로 삐져나간 자식 요소 찾기
                    const out = [...el.querySelectorAll('*')].filter(c => {
                        const b = c.getBoundingClientRect();
                        return b.width && (b.right > r.right + 1 || b.bottom > r.bottom + 1 ||
                                           b.left < r.left - 1 || b.top < r.top - 1);
                    }).map(c => (c.innerText || c.tagName).trim().slice(0, 30));
                    return {w: Math.round(r.width), h: Math.round(r.height),
                            overflow: el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1,
                            out};
                }"""
            )
            name = f"card{i + 1:02d}.png"
            card.screenshot(path=str(folder / name))
            note = ""
            if (info["w"], info["h"]) != (SIZE, SIZE):
                note += f" 크기 {info['w']}x{info['h']} (1080x1080이어야 함)"
            if info["overflow"] or info["out"]:
                note += " 넘침: " + ", ".join(info["out"][:3] or ["내용이 카드보다 큼"])
            if note:
                problems.append(f"{name}{note}")
            print(f"{name} 저장{' -' + note if note else ''}")
        browser.close()

    if count != EXPECTED:
        problems.append(f"카드가 {count}장입니다 ({EXPECTED}장이어야 함)")
    print(f"\n{count}장 저장: {folder}")
    if problems:
        print("경고:\n  " + "\n  ".join(problems))
        sys.exit(2)


if __name__ == "__main__":
    main()
