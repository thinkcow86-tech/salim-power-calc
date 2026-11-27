#!/usr/bin/env python3
"""
blogger_embed_test.py — embed_blogger.html 조각을 Blogger 테마와 비슷한 CSS 를 가진
가짜 페이지에 넣고, ①테마 CSS 와 서로 침범하지 않는지 ②계산·안전 진단이 그대로
동작하는지 ③모바일 가로 스크롤이 없는지 실제 Chromium 으로 확인한다.

실행: python3 tests/blogger_embed_test.py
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
os.environ.setdefault(
    "LD_LIBRARY_PATH", "/workspace/.cache/chs-dl/libs/usr/lib/x86_64-linux-gnu"
)

from playwright.sync_api import sync_playwright  # noqa: E402

PASS, FAIL, FAILURES = 0, 0, []


def check(label, actual, expected):
    global PASS, FAIL
    if actual == expected:
        PASS += 1
    else:
        FAIL += 1
        FAILURES.append(f"{label}: 기대 {expected!r}, 실제 {actual!r}")


def check_true(label, cond, detail=""):
    check(label + (f" ({detail})" if detail else ""), bool(cond), True)


THEME = """
/* Blogger 테마 흉내: 흔히 쓰이는 범용 선택자로 일부러 충돌을 유도 */
body { margin: 0; font-family: Georgia, "Times New Roman", serif; background: #ffffff; color: #2b2b2b; font-size: 16px; }
.wrap { max-width: 1000px; margin: 0 auto; padding: 0 24px; }
.site-header { padding: 28px 0 12px; border-bottom: 1px solid #e6e6e6; }
.site-header h1 { margin: 0; font-size: 26px; font-family: Georgia, serif; }
.post-body { padding: 24px 0 40px; font-size: 15px; line-height: 1.8; }
.post-body h2 { font-family: Georgia, serif; font-size: 22px; }
.post-body button { background: #eeeeee; border: 1px solid #cccccc; padding: 6px 10px; font-family: inherit; }
.post-body .card { background: #fafafa; border: 1px solid #eeeeee; padding: 8px; }
.post-body .wrap { padding: 0; }
.post-body input { border: 1px solid #ccc; padding: 4px; }
.post-body table { width: 100%; font-size: 14px; }
.post-body a { color: #1a0dab; text-decoration: underline; }
.site-footer { padding: 30px 0; color: #888; font-size: 12px; }
"""


def build_page(fragment: str) -> str:
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>살림비용노트 — 가전 전기요금·멀티탭 안전 계산기 (테마 시뮬레이션)</title>
<style>{THEME}</style></head>
<body>
<header class="site-header"><div class="wrap"><h1>살림비용노트</h1></div></header>
<div class="wrap"><div class="post-body">
{fragment}
</div></div>
<footer class="site-footer"><div class="wrap">ⓒ 살림비용노트</div></footer>
<script>
// Blogger 는 페이지 로드 후 위젯 스크립트를 다시 돈다. 조각 안 스크립트도 실행되는지 확인용 표식.
window.__bloggerSimLoaded = true;
</script>
</body></html>
"""


def main():
    fragment = (ROOT / "embed_blogger.html").read_text(encoding="utf-8")
    tmp = pathlib.Path(tempfile.mkdtemp()) / "blogger_sim.html"
    tmp.write_text(build_page(fragment), encoding="utf-8")
    url = tmp.as_uri()

    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])

        # ── 데스크톱 ─────────────────────────────────
        ctx = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.goto(url)
        page.wait_for_load_state("load")
        page.wait_for_timeout(400)

        check("초기 총액", page.inner_text("#total-bill"), "57,760원")
        check("프리셋 16개", page.locator("#presets .preset").count(), 16)

        # 테마 침범 여부
        check_true("테마 body 폰트 유지(위젯 밖)", "Georgia" in (page.evaluate(
            "() => getComputedStyle(document.querySelector('.site-header h1')).fontFamily") or ""))
        check("위젯 패널 배경 = 표면색", page.evaluate(
            "() => getComputedStyle(document.querySelector('#pcc-app .panel')).backgroundColor"), "rgb(255, 253, 249)")
        check("위젯 wrap 패딩 = 20px(952px 컨테이너 기본값)", page.evaluate(
            "() => getComputedStyle(document.querySelector('#pcc-app .hero .wrap')).paddingLeft"), "20px")
        check("위젯 페이지 배경 = #f6f3ec", page.evaluate(
            "() => getComputedStyle(document.querySelector('#pcc-app')).backgroundColor"), "rgb(246, 243, 236)")
        check_true("테마 body 배경 유지", page.evaluate(
            "() => getComputedStyle(document.body).backgroundColor") == "rgb(255, 255, 255)")

        # 동작
        page.click('#presets .preset[data-preset="washer"]')
        check("세탁기 후 총액", page.inner_text("#total-bill"), "67,030원")
        page.click('#presets .preset[data-preset="dryer"]')
        page.click('#presets .preset[data-preset="induction"]')
        check("3개 추가 후 총액", page.inner_text("#total-bill"), "100,080원")
        check("3단계 상승 배지", page.inner_text("#tier-badge"), "2단계 → 3단계")
        for i in range(3):
            page.locator("#selected .item .check input").nth(i).check()
        check("멀티탭 위험", page.inner_text("#safety-pill"), "위험")
        check("멀티탭 전류", page.inner_text("#safety-amp"), "33.6 A")
        check("하단 바 위험", "위험" in page.inner_text("#sticky-safety"), True)
        page.screenshot(path=str(ROOT / "screenshots" / "blogger-sim-desktop.png"), full_page=False)

        # ── 모바일 ───────────────────────────────────
        m = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
            is_mobile=True,
            has_touch=True,
        )
        mp = m.new_page()
        mp.on("pageerror", lambda e: errors.append(f"pageerror(mobile): {e}"))
        mp.goto(url)
        mp.wait_for_load_state("load")
        mp.wait_for_timeout(300)
        check("모바일 초기 총액", mp.inner_text("#total-bill"), "57,760원")
        check_true("모바일 가로 스크롤 없음", mp.evaluate(
            "() => document.documentElement.scrollWidth <= window.innerWidth + 1"),
            f"scrollWidth={mp.evaluate('() => document.documentElement.scrollWidth')}")
        mp.click('#presets .preset[data-preset="washer"]')
        check("모바일 세탁기 후 총액", mp.inner_text("#total-bill"), "67,030원")
        mp.locator("#selected .item .check input").first.check()
        check("모바일 안전 진단", mp.inner_text("#safety-pill"), "안전")
        mp.screenshot(path=str(ROOT / "screenshots" / "blogger-sim-mobile.png"), full_page=False)

        # 320px
        s = browser.new_context(viewport={"width": 320, "height": 720}, is_mobile=True, has_touch=True)
        sp = s.new_page()
        sp.goto(url)
        sp.wait_for_load_state("load")
        sp.wait_for_timeout(300)
        check_true("320px 가로 스크롤 없음", sp.evaluate(
            "() => document.documentElement.scrollWidth <= window.innerWidth + 1"),
            f"scrollWidth={sp.evaluate('() => document.documentElement.scrollWidth')}")

        browser.close()

    check("콘솔/페이지 오류 없음", errors, [])
    print(f"통과 {PASS} / 실패 {FAIL}")
    if FAILURES:
        print("\n".join(" - " + f for f in FAILURES))
    print("시뮬레이션 파일:", tmp)
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
