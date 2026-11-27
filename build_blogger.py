#!/usr/bin/env python3
"""
build_blogger.py — index.html + style.css + tariff.js + app.js 를
Blogger 페이지 'HTML 보기'에 붙여넣을 수 있는 조각(embed_blogger.html)으로 만든다.

embed.html 과 다른 점:
- <!doctype>/<html>/<head>/<body> 없이 본문 조각만 남긴다 (Blogger 페이지 본문에 삽입).
- CSS 의 모든 선택자에 #pcc-app 접두사를 붙여 블로그 테마 CSS 와 서로 침범하지 않게 한다.
  (:root → #pcc-app, body → #pcc-app, html 규칙은 버림, * → #pcc-app, #pcc-app *)
- 본문 전체를 <div id="pcc-app"> 로 감싼다.

실행: python3 build_blogger.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
SCOPE = "#pcc-app"

html = (ROOT / "index.html").read_text(encoding="utf-8")
css = (ROOT / "style.css").read_text(encoding="utf-8")
tariff = (ROOT / "tariff.js").read_text(encoding="utf-8")
app = (ROOT / "app.js").read_text(encoding="utf-8")


# ── 1. CSS 스코프 처리 ────────────────────────────────────────────
def split_selectors(sel: str):
    """쉼표로 선택자 목록을 나눈다. (괄호·대괄호 안의 쉼표는 무시)"""
    out, buf, depth = [], [], 0
    for ch in sel:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if "".join(buf).strip():
        out.append("".join(buf).strip())
    return [s for s in out if s]


def scope_selector(sel: str):
    sel = sel.strip()
    if not sel:
        return None
    if sel == "html" or sel.startswith("html "):
        return None  # html 전용 규칙은 버린다
    if sel == ":root":
        return SCOPE
    if sel == "body":
        return SCOPE
    if sel == "*":
        return f"{SCOPE}, {SCOPE} *"
    if sel.startswith("body "):
        return f"{SCOPE} " + sel[len("body "):]
    return f"{SCOPE} {sel}"


def scope_css(css_text: str) -> str:
    """최상위 규칙을 훑어 선택자에 스코프 접두사를 붙인다. @media 는 재귀 처리."""
    out = []
    i, n = 0, len(css_text)
    while i < n:
        # 다음 '{' 또는 끝까지의 prelude
        j = css_text.find("{", i)
        if j == -1:
            out.append(css_text[i:])
            break
        prelude = css_text[i:j]
        # 주석이 prelude 에 섞여 있을 수 있으니 그대로 두고 선택자 부분만 처리
        comments = re.findall(r"/\*.*?\*/", prelude, flags=re.S)
        sel_text = re.sub(r"/\*.*?\*/", "", prelude, flags=re.S)
        prefix = "".join(c.strip() + "\n" for c in comments)
        stripped = sel_text.strip()
        if (
            stripped.startswith("@media")
            or stripped.startswith("@supports")
            or stripped.startswith("@container")
        ):
            # 본문 블록 전체를 찾아 재귀
            depth, k = 1, j + 1
            while k < n and depth:
                if css_text[k] == "{":
                    depth += 1
                elif css_text[k] == "}":
                    depth -= 1
                k += 1
            inner = css_text[j + 1:k - 1]
            out.append(f"{prefix}{stripped} {{\n")
            out.append(scope_css(inner))
            out.append("}\n")
            i = k
            continue
        if stripped.startswith("@"):
            # @font-face/@keyframes 등: 선택자 없음 → 그대로 복사
            depth, k = 1, j + 1
            while k < n and depth:
                if css_text[k] == "{":
                    depth += 1
                elif css_text[k] == "}":
                    depth -= 1
                k += 1
            out.append(prefix + css_text[j:k])
            i = k
            continue

        # 일반 규칙
        depth, k = 1, j + 1
        while k < n and depth:
            if css_text[k] == "{":
                depth += 1
            elif css_text[k] == "}":
                depth -= 1
            k += 1
        body = css_text[j + 1:k - 1]

        # prelude 안의 주석은 앞에 그대로 남기고, 나머지를 선택자로 처리
        scoped = [s for s in (scope_selector(x) for x in split_selectors(sel_text)) if s]
        if not scoped:
            i = k
            continue
        out.append(f"{prefix}{',\n'.join(scoped)} {{{body}}}\n")
        i = k
    return "".join(out)


scoped_css = scope_css(css)

# 하위 요소 전역 상속 방지용 최소 규칙
scoped_css = (
    f"{SCOPE} {{ display: block; }}\n" + scoped_css
)


# ── 1-b. Blogger 의 문자 변환 방어 ─────────────────────────────────
# Blogger 는 <style>/<script> 안의 비ASCII 문자를 &#9652; 같은 엔티티로 바꿔 저장한다.
# 마크업 안에서는 브라우저가 다시 해석하지만 스크립트·스타일 안에서는 글자 그대로 남아
# 화면에 '&#183;' 처럼 보인다. 그래서 CSS 는 CSS 이스케이프, JS 는 \uXXXX 로 미리 바꿔 둔다.

def css_escape_non_ascii(text: str) -> str:
    return re.sub(r"[^\x00-\x7F]", lambda m: f"\\{ord(m.group(0)):X} ", text)


def js_escape_non_ascii(text: str) -> str:
    def repl(m):
        cp = ord(m.group(0))
        if cp > 0xFFFF:
            cp -= 0x10000
            return f"\\u{0xD800 + (cp >> 10):04X}\\u{0xDC00 + (cp & 0x3FF):04X}"
        return f"\\u{cp:04X}"

    return re.sub(r"[^\x00-\x7F]", repl, text)


safe_css = css_escape_non_ascii(scoped_css)
safe_tariff = js_escape_non_ascii(tariff.strip())
safe_app = js_escape_non_ascii(app.strip())


# ── 2. 본문 추출 ─────────────────────────────────────────────────
body = html.split("<body>", 1)[1].rsplit("</body>", 1)[0]
body = re.sub(r'<script src="(?:tariff|app)\.js"></script>', "", body)
body = body.strip()


# ── 3. 조각 조립 ─────────────────────────────────────────────────
fragment = f"""<!-- 가전 소비전력·전기요금 & 멀티탭 안전 계산기 (살림비용노트) -->
<style>
{safe_css.strip()}
</style>

<div id="pcc-app">
{body}
</div>

<script>
{safe_tariff}
</script>
<script>
{safe_app}
</script>
"""

out = ROOT / "embed_blogger.html"
out.write_text(fragment, encoding="utf-8")

# 검증
problems = []
for pat, label in [
    (r'<html', "html 태그"),
    (r'<body', "body 태그"),
    (r'<!doctype', "doctype"),
    (r'src="(?:tariff|app)\.js"', "외부 스크립트 참조"),
    (r'href="style\.css"', "외부 스타일 참조"),
]:
    if re.search(pat, fragment, flags=re.I):
        problems.append(label)
# 엔티티 변환 방어 검증: 스타일/스크립트 블록에 비ASCII 문자가 남아 있으면 실패
leftovers = []
for block in re.findall(r"<(style|script)[^>]*>(.*?)</\1>", fragment, flags=re.S):
    non_ascii = re.findall(r"[^\x00-\x7F]", block[1])
    if non_ascii:
        leftovers.append((block[0], len(non_ascii)))
print("스타일/스크립트 내 비ASCII 문자:", leftovers if leftovers else "없음 (모두 이스케이프)")
print(f"embed_blogger.html 생성: {out} ({len(fragment)//1024}KB)")
print("남은 문제:", problems if problems else "없음")
print("스코프 규칙 수:", scoped_css.count("#pcc-app"))
