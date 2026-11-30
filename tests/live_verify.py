#!/usr/bin/env python3
"""
live_verify.py — 배포된 실제 URL 을 Chromium 으로 열어 데스크톱·모바일에서
계산·안전 진단이 동작하는지 확인하고 스크린샷을 남긴다.

대상:
  1) Cloudflare Pages  https://salim-power-calc.pages.dev/   (대표 URL)
  2) GitHub Pages      https://thinkcow86-tech.github.io/salim-power-calc/
  3) 살림비용노트       https://salimcostnote.blogspot.com/p/blog-page_20.html

실행: python3 tests/live_verify.py
"""
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = pathlib.Path("/workspace/handoffs/🚀-전기요금-계산기-github-pages-블로그-배포/screenshots")
OUT.mkdir(parents=True, exist_ok=True)

CHROME = os.environ.get(
    "CHROME_PATH",
    "/workspace/.cache/chs-dl/chrome-headless-shell-linux64/chrome-headless-shell",
)
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.cache/chs-dl/libs/usr/lib/x86_64-linux-gnu")

from playwright.sync_api import sync_playwright  # noqa: E402

PASS, FAIL, FAILURES = 0, 0, []

SITES = {
    "cloudflare": "https://salim-power-calc.pages.dev/",
    "ghpages": "https://thinkcow86-tech.github.io/salim-power-calc/",
    "blogger": "https://salimcostnote.blogspot.com/p/blog-page_20.html",
}
SCOPE = {"cloudflare": "", "ghpages": "", "blogger": "#pcc-app "}


def check(label, actual, expected):
    global PASS, FAIL
    if actual == expected:
        PASS += 1
    else:
        FAIL += 1
        FAILURES.append(f"{label}: 기대 {expected!r}, 실제 {actual!r}")


def run_page(browser, name, url, shot_prefix):
    sc = SCOPE[name]
    errors = []
    for label, vp, mobile in (("desktop", {"width": 1280, "height": 900}, False),
                              ("mobile", {"width": 390, "height": 844}, True)):
        ctx = browser.new_context(
            viewport=vp,
            device_scale_factor=2 if mobile else 1,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
            is_mobile=mobile,
            has_touch=mobile,
        )
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(f"pageerror({label}): {e}"))
        page.goto(url, wait_until="load")
        page.wait_for_timeout(1200)

        check(f"[{name}/{label}] 초기 청구액", page.inner_text(f"{sc}#total-bill"), "57,760원")
        check(f"[{name}/{label}] 프리셋 16개", page.locator(f"{sc}#presets .preset").count(), 16)
        check(f"[{name}/{label}] 본문 안내에 엔티티 노출 없음",
              "&#" in (page.inner_text(f"{sc}#base-hint") + page.inner_text(f"{sc}.lede")), False)
        check(f"[{name}/{label}] 스타일 적용(패널 배경)",
              page.evaluate(f"() => getComputedStyle(document.querySelector('{sc}.panel')).backgroundColor"),
              "rgb(255, 253, 249)")

        page.click(f'{sc}#presets .preset[data-preset="washer"]')
        page.click(f'{sc}#presets .preset[data-preset="dryer"]')
        page.click(f'{sc}#presets .preset[data-preset="induction"]')
        check(f"[{name}/{label}] 3개 추가 후 청구액", page.inner_text(f"{sc}#total-bill"), "100,080원")
        check(f"[{name}/{label}] 누진 단계 상승", page.inner_text(f"{sc}#tier-badge"), "2단계 → 3단계")

        for i in range(3):
            page.locator(f"{sc}#selected .item .check input").nth(i).check()
        check(f"[{name}/{label}] 멀티탭 판정", page.inner_text(f"{sc}#safety-pill"), "위험")
        check(f"[{name}/{label}] 멀티탭 전류", page.inner_text(f"{sc}#safety-amp"), "33.6 A")
        check(f"[{name}/{label}] 하단 바 문구", "위험" in page.inner_text(f"{sc}#sticky-safety"), True)
        check(f"[{name}/{label}] 엔티티 노출 없음(하단 바)", "&#" in page.inner_text(f"{sc}#sticky-safety"), False)

        check(f"[{name}/{label}] 가로 스크롤 없음", page.evaluate(
            "() => document.documentElement.scrollWidth <= window.innerWidth + 1"), True)

        page.locator(f"{sc}.safety-card").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.screenshot(path=str(OUT / f"{shot_prefix}-{label}.png"))
        ctx.close()
    return errors


def main():
    all_errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for name, url in SITES.items():
            all_errors += run_page(browser, name, url, name)
        browser.close()

    check("페이지 오류 없음", all_errors, [])
    print(f"통과 {PASS} / 실패 {FAIL}")
    if FAILURES:
        print("\n".join(" - " + f for f in FAILURES))
    print("스크린샷:", OUT)
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
