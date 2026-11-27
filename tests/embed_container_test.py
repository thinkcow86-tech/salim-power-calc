#!/usr/bin/env python3
"""
embed_container_test.py — embed_blogger.html 조각을 '뷰포트보다 좁은 컬럼'에 넣었을 때
레이아웃이 위젯 폭(컨테이너)을 기준으로 바뀌는지 실제 Chromium 으로 확인한다.

배경(2026-11-27): 살림비용노트 본문 폭은 810px 인데, 디자인의 반응형이 뷰포트 기준이라
데스크톱(1920)에서 810px 안에 2열이 강제로 들어가
  · 가전 타일 이름이 글자 단위로 쪼개지고("제습 기")
  · sticky 결과 패널이 전폭 안전진단 카드 위를 덮어 눈금 라벨이 겹쳐 보였다.
컨테이너 쿼리로 바꾼 뒤 810px 에서는 1열, 1100px 이상에서만 2열이 되는지 확인한다.

실행: python3 tests/embed_container_test.py
"""
import os
import pathlib
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent

CHROME = os.environ.get(
    "CHROME_PATH",
    "/workspace/.cache/chs-dl/chrome-headless-shell-linux64/chrome-headless-shell",
)

PASS, FAIL, FAILURES, NOTES = 0, 0, [], []


def check(label, actual, expected):
    global PASS, FAIL
    if actual == expected:
        PASS += 1
    else:
        FAIL += 1
        FAILURES.append(f"{label}: 기대 {expected!r}, 실제 {actual!r}")


def check_true(label, cond, detail=""):
    check(label + (f" ({detail})" if detail else ""), bool(cond), True)


def note(msg):
    NOTES.append(msg)


THEME = """
body { margin: 0; font-family: Georgia, serif; background: #fff; color: #2b2b2b; }
.frame { margin: 0 auto; background: #fff; padding: 0; }
.post-body { padding: 24px 0 40px; }
.post-body h2 { font-family: Georgia, serif; }
.post-body a { color: #1a0dab; }
"""


def build_page(fragment: str, width: int) -> str:
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>{THEME}</style></head>
<body>
<div class="frame" style="width:{width}px">
  <div class="post-body">
{fragment}
  </div>
</div>
</body></html>
"""


def track_count(page, sel):
    return len(page.evaluate(
        f"() => getComputedStyle(document.querySelector('{sel}')).gridTemplateColumns.split(' ').filter(Boolean)"
    ))


def overlap(page, sel_a, sel_b):
    return page.evaluate(
        """([a, b]) => {
            const ra = document.querySelector(a).getBoundingClientRect();
            const rb = document.querySelector(b).getBoundingClientRect();
            const w = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left);
            const h = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
            return Math.round(Math.max(0, w) * Math.max(0, h));
        }""",
        [sel_a, sel_b],
    )


def main():
    from playwright.sync_api import sync_playwright

    fragment = (ROOT / "embed_blogger.html").read_text(encoding="utf-8")
    errors = []

    def page_for(browser, width, vw, vh, mobile=False):
        tmp = pathlib.Path(tempfile.mkdtemp()) / f"embed_{width}.html"
        tmp.write_text(build_page(fragment, width), encoding="utf-8")
        ctx = browser.new_context(
            viewport={"width": vw, "height": vh},
            device_scale_factor=1,
            locale="ko-KR",
            is_mobile=mobile,
            has_touch=mobile,
        )
        p = ctx.new_page()
        p.on("pageerror", lambda e: errors.append(f"pageerror({width}): {e}"))
        p.on("console", lambda m: errors.append(f"console.{m.type}({width}): {m.text}")
             if m.type == "error" else None)
        p.goto(tmp.as_uri())
        p.wait_for_load_state("load")
        p.wait_for_timeout(400)
        return p

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])

        # ── A. 살림비용노트 실제 폭: 810px 컨테이너 / 1920×991 데스크톱 뷰포트 ──
        p = page_for(browser, 810, 1920, 991)
        check("810 컨테이너 폭", round(p.evaluate(
            "() => document.querySelector('#pcc-app').getBoundingClientRect().width")), 810)
        check("810: 그리드 1열", track_count(p, "#pcc-app .grid"), 1)
        check("810: 결과 패널 sticky 아님", p.evaluate(
            "() => getComputedStyle(document.querySelector('#pcc-app .result')).position"), "static")
        check("810: 페이지 가로 스크롤 없음", p.evaluate(
            "() => document.documentElement.scrollWidth <= window.innerWidth + 1"), True)

        # 가전을 고르고 같은 멀티탭에 체크해야 안전 눈금이 그려진다
        p.click('#pcc-app .preset[data-preset="washer"]')
        p.wait_for_timeout(150)
        check("810: 세탁기 추가 후 총액", p.inner_text("#total-bill"), "67,030원")
        p.locator("#selected .item .check input").first.check()
        p.wait_for_timeout(150)
        check("810: 안전 진단", p.inner_text("#safety-pill"), "안전")

        check_true("810: 안전 눈금이 카드 안에 머뭄", p.evaluate(
            """() => {
                const g = document.querySelector('#pcc-app .gauge-scale').getBoundingClientRect();
                const s = document.querySelector('#pcc-app .safety').getBoundingClientRect();
                return g.width > 0 && g.right <= s.right + 1 && g.left >= s.left - 1;
            }"""))
        check("810: 눈금↔결과 패널 겹침 면적", overlap(p, "#pcc-app .gauge-scale", "#pcc-app .result"), 0)
        check("810: 안전 카드↔결과 패널 겹침 면적", overlap(p, "#pcc-app .safety", "#pcc-app .result"), 0)
        names = p.evaluate(
            """() => [...document.querySelectorAll('#pcc-app .preset .p-name')]
                    .map(e => [e.textContent, Math.round(e.getBoundingClientRect().height)])""")
        two_line = [n for n, h in names if h > 24]
        check_true("810: 가전 이름 모두 한 줄", not two_line, f"두 줄 이상={two_line}")
        note("810 가전 이름 높이 예시: " + ", ".join(f"{n}={h}" for n, h in names[:4]))
        p.screenshot(path=str(ROOT / "screenshots" / "embed-810-desktop.png"), full_page=False)

        # 스크롤해서 안전 카드가 화면에 들어온 뒤에도 겹치지 않는지
        p.evaluate("() => document.querySelector('#pcc-app .safety').scrollIntoView({block:'center'})")
        p.wait_for_timeout(200)
        check("810: 스크롤 후 눈금↔패널 겹침", overlap(p, "#pcc-app .gauge-scale", "#pcc-app .result"), 0)
        p.screenshot(path=str(ROOT / "screenshots" / "embed-810-safety.png"), full_page=False)

        # ── B. 넓은 컨테이너: 1100px / 1400×1000 → 2열 + sticky 유지 ──
        w = page_for(browser, 1100, 1400, 1000)
        check("1100: 그리드 2열", track_count(w, "#pcc-app .grid"), 2)
        check("1100: 결과 패널 sticky", w.evaluate(
            "() => getComputedStyle(document.querySelector('#pcc-app .result')).position"), "sticky")
        check("1100: 위젯 wrap 패딩 32px", w.evaluate(
            "() => getComputedStyle(document.querySelector('#pcc-app .hero .wrap')).paddingLeft"), "32px")
        w.evaluate("() => document.querySelector('#pcc-app .safety').scrollIntoView({block:'center'})")
        w.wait_for_timeout(200)
        area = overlap(w, "#pcc-app .gauge-scale", "#pcc-app .result")
        note(f"1100: 스크롤 후 눈금↔패널 겹침 면적 = {area}px² (넓은 화면의 sticky 동작)")
        w.screenshot(path=str(ROOT / "screenshots" / "embed-1100-desktop.png"), full_page=False)

        # ── C. 좁은 컨테이너 ──
        for width, vw in ((390, 390), (320, 320)):
            m = page_for(browser, width, vw, 844 if width == 390 else 720, mobile=True)
            check(f"{width}: 1열", track_count(m, "#pcc-app .grid"), 1)
            check(f"{width}: 가로 스크롤 없음", m.evaluate(
                "() => document.documentElement.scrollWidth <= window.innerWidth + 1"), True)
            if width == 390:
                m.screenshot(path=str(ROOT / "screenshots" / "embed-390-mobile.png"), full_page=False)

        browser.close()

    check("콘솔/페이지 오류 없음", errors, [])
    print(f"통과 {PASS} / 실패 {FAIL}")
    if FAILURES:
        print("\n".join(" - " + f for f in FAILURES))
    for n in NOTES:
        print(" · " + n)
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
