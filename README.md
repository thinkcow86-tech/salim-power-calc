# ⚡ 가전 소비전력·전기요금 & 멀티탭 용량 안전 계산기

한국 주택용 전기요금(누진제)과 멀티탭 동시 사용 용량을 한 화면에서 계산하는 무료 정적 웹 도구입니다.
외부 라이브러리·폰트·이미지 요청이 전혀 없어 GitHub Pages, Cloudflare Pages, Blogger 어디에나 그대로 올릴 수 있습니다.

- 작업 폴더: `web-tools/power-cost-calculator/`
- 요금 기준 확인일: **2026-11-20**
- 화면: 모바일 우선(390px 기준) → 320px·768px·1280px·1440px 확인 완료
- 디자인: 2026-11-27 `design-taste-frontend`(Taste) 기준으로 전면 리디자인

## 파일 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 화면 구조 (한국어 카피, 접근성 속성 포함) |
| `style.css` | 디자인 토큰·반응형 스타일 (외부 폰트 없음) |
| `tariff.js` | 요금 계산 코어 (브라우저 `window.Tariff` / Node `require` 양쪽 지원) |
| `app.js` | 화면 조작·상태 관리 |
| `embed.html` | 위 4개를 하나로 합친 단일 파일 (Blogger 붙여넣기용, `build_embed.py`로 생성) |
| `build_embed.py` | `index.html` + CSS + JS → `embed.html` 빌드 |
| `embed_blogger.html` | Blogger 페이지 HTML 편집기에 붙여넣는 조각 (`build_blogger.py`가 생성) |
| `build_blogger.py` | CSS 스코프(`#pcc-app`) + Blogger 엔티티 변환 방어 빌드 |
| `tests/blogger_embed_test.py` | Blogger 테마를 흉내낸 페이지에서 위젯 격리·동작·반응형 확인 (19개) |
| `tests/live_verify.py` | 배포된 실제 URL 두 곳을 데스크톱·모바일로 열어 확인 + 스크린샷 (45개) |
| `tests/tariff.test.js` | 요금·안전 판정 단위 테스트 60개 (Node) |
| `tests/browser_test.py` | 실제 Chromium 동작·계산·반응형 테스트 56개 + 스크린샷 |
| `tests/structure_check.py` | HTML 태그·id·참조 무결성, CSS 괄호 균형 점검 |
| `screenshots/` | 검증 시 촬영한 화면 캡처 |

## 기능

1. **가전 프리셋 16종 + 직접 입력** — 세탁기·건조기·에어프라이어·전자레인지·인덕션·전기포트·전기히터·전기장판·제습기·냉장고·TV·컴퓨터·공기청정기·선풍기·헤어드라이어·로봇청소기.
   각 가전의 소비전력(W)·하루 사용시간·한 달 사용일수를 직접 수정할 수 있습니다.
2. **누진제 청구액** — 현재 월 사용량과 주거 형태(저압/고압), 계절(기타·하계·동계)을 넣으면
   가전을 더했을 때의 **월 추가 요금·총 청구액·누진 단계 상승 여부**를 계산합니다.
3. **멀티탭 안전 진단** — '같은 멀티탭'에 체크한 가전의 정격 소비전력 합계와 220V 전류(A)를 계산해
   일반 멀티탭(2,800W·12.7A) / 고용량(4,000W·16A) / 15A 차단기(약 3,300W) 기준으로 안전·주의·위험을 표시합니다.
4. **수익화 영역** — 결과 아래에 살림비용노트 링크, 광고 슬롯(`data-slot="ad-1"`, 비어 있음), 쿠팡 파트너스 제휴 카드 2개(`data-slot="affiliate-1/2"`, 2026-11-25 링크·대가성 문구 적용)가 있습니다.

## 디자인 시스템 (2026-11-27 리디자인)

| 항목 | 값 |
| --- | --- |
| 바탕 / 표면 | `#f6f3ec` 종이색 / `#fffdf9` |
| 잉크 | `#14202b` (본문 `#414d59`, 보조 `#5b6670` — 모두 4.5:1 이상) |
| 액센트 | 구리 `#c8501e` 하나 (글자용 `#a63f12`). 보라·파랑 그라데이션 없음 |
| 의미색 | 안전 `#0f6b4f` · 주의 `#8a5a10` · 위험 `#b42318` (항상 글자와 함께) |
| 활자 | 시스템 폰트 한 계열, h1 46/30 · h2 21 · 본문 16 · 라벨 13, 숫자 tabular-nums |
| 형태 | 라디우스 14/10/12px 세 단계, 1px 헤어라인, 그림자는 호버에서만 |
| 아이콘 | 가전 16종 인라인 SVG 라인 아이콘(24px, stroke 1.5). 이모지 사용 안 함 |
| 레이아웃 | 1024px 이상 2열(입력 `1fr` + 결과 404px, 높이 880px 이상이면 sticky). 그 아래 1열 |
| 모바일 하단 바 | 결과 카드가 화면에 들어오면 자동으로 내려가 같은 정보를 두 번 보여주지 않음 |
| 접근성 | 대비 4.5:1 이상, 탭 타깃 44px, 포커스 링 즉시 표시, `prefers-reduced-motion` 존중 |

외부 폰트·이미지·라이브러리 요청은 여전히 0건입니다(아이콘은 인라인 SVG).

## 적용한 요금표 (2026-11-20 확인)

| 구분 | 1단계 | 2단계 | 3단계 |
| --- | --- | --- | --- |
| 저압 기본요금 | 910원 | 1,600원 | 7,300원 |
| 저압 전력량 | 120.0원 | 214.6원 | 307.3원 |
| 고압 기본요금 | 730원 | 1,260원 | 6,060원 |
| 고압 전력량 | 105.0원 | 174.0원 | 242.3원 |
| 구간(기타 계절) | ~200kWh | 201~400kWh | 400kWh 초과 |
| 구간(하계 7~8월) | ~300kWh | 301~450kWh | 450kWh 초과 |

- 기본·전력량요금: 한전 「주택용 전력」 요금표 **2023-11-09 시행분이 현행**(2026-11-20 기준 개정 공지 없음)
- 기후환경요금 **9.0원/kWh** (2023-01-01부터)
- 연료비조정요금 **+5.0원/kWh** — 2026년 4분기(10~12월분). 한전 2026-09-21 공지에서 필요단가 7.3원 → 상한 ±5원 적용해 5.0원 확정, 기본·전력량·기후환경요금은 동결
- 부가가치세 **10%**, 전력산업기반기금 **2.7%**(2025-07 사용분부터, 그 전 3.2%) — 전기요금계 기준
- 1,000kWh 초과분은 하계·동계에 슈퍼유저 요율(저압 736.2원 / 고압 601.3원)
- 청구금액 10원 미만 절사, 저압 월 최저요금 1,000원

출처
- 한전 전기요금표: <https://home.kepco.co.kr/kepco/front/html/CY/E/E/CYEEHP00101.html>
- 2026년 4분기 연료비조정단가 공지: <https://www.kepco.co.kr/home/media/newsroom/notice/boardView.do?boardMngNo=14&boardNo=2759>
- 법제처 생활법령(기본공급약관 제67조): <https://www.easylaw.go.kr/CSP/IssueQaRetrieve.laf?issueqaSeq=407>

### 갱신해야 하는 값

| 값 | 위치 | 주기 |
| --- | --- | --- |
| `TARIFF.fuel` (연료비조정단가) | `tariff.js` | 분기마다 (한전이 적용월 전월 21일경 공지) |
| `TARIFF.fuelPeriod` 표기 | `tariff.js` | 위와 같음 |
| `TARIFF.climate` (기후환경요금) | `tariff.js` | 개정 시 |
| 기본요금·전력량요금 표 | `tariff.js` + `index.html`의 요금 근거 표 | 요금표 개정 시 |
| `checkedAt` / 화면 배지 날짜 | `tariff.js`, `index.html` | 위 항목을 고칠 때마다 |

## 검증

```bash
# 1) 계산 로직 단위 테스트 (Node 18+)
node tests/tariff.test.js          # 60개 통과

# 2) HTML·CSS 구조 점검
python3 tests/structure_check.py   # 통과

# 3) 실제 브라우저 동작 + 스크린샷 (Playwright 필요)
python3 tests/browser_test.py      # 56개 통과, screenshots/ 생성
```

확인한 값(공개 자료 게시값과 일치)

| 조건 | 청구액 |
| --- | --- |
| 저압·기타계절 250kWh | 44,880원 |
| 저압·기타계절 300kWh | 57,760원 |
| 저압·기타계절 450kWh | 108,050원 |
| 저압·하계 400kWh | 72,860원 |
| 저압·하계 500kWh | 110,280원 |
| 고압·기타계절 300kWh | 49,420원 |

## 배포

### A. GitHub Pages (0원)

```bash
cd web-tools/power-cost-calculator
git init
git add index.html style.css tariff.js app.js
git commit -m "feat: 가전 전기요금 계산기"
git branch -M main
git remote add origin https://github.com/<사용자계정>/<저장소>.git
git push -u origin main
```

저장소 → Settings → Pages → Source `Deploy from a branch` → Branch `main` / `root` 저장.
1~2분 뒤 `https://<사용자계정>.github.io/<저장소>/` 에서 열립니다.

### B. Cloudflare Pages (0원)

1. dash.cloudflare.com → Workers & Pages → Pages → Connect to Git
2. 저장소 선택, Build command 비움, Output directory `/`(또는 저장소 루트)
3. Deploy → `https://<프로젝트>.pages.dev`

### C. 살림비용노트(Blogger)에 넣기

**지금 배포된 상태 (2026-12-01)**

| 배포처 | 주소 |
| --- | --- |
| **Cloudflare Pages (대표 URL)** | https://salim-power-calc.pages.dev/ |
| GitHub Pages (이전 단독 링크, 계속 열림) | https://thinkcow86-tech.github.io/salim-power-calc/ |
| GitHub 저장소 | https://github.com/thinkcow86-tech/salim-power-calc |
| 살림비용노트 도구 페이지 (임베드) | https://salimcostnote.blogspot.com/p/blog-page_20.html |

대표 URL 은 Cloudflare Pages 다(2026-12-01 결정). 단독 링크로 안내할 때는 이 주소를 쓰고, `index.html` 의 canonical 도 같은 주소를 가리킨다. GitHub Pages 주소는 예전 링크라 지우지 않고 그대로 둔다.
Cloudflare Pages 와 GitHub Pages 모두 `main` 브랜치 루트를 그대로 서빙한다. 파일을 고치면 저장소에 반영 → 두 곳 모두 자동 재빌드 순서.

**Blogger 페이지 갱신 절차 (실제로 쓴 방법)**

1. `python3 build_blogger.py` → `embed_blogger.html` 생성 (index.html·style.css·tariff.js·app.js 수정 후 매번)
2. 생성한 파일을 저장소에 올린 뒤, GitHub의 파일 화면에서 **Copy raw file**
3. Blogger 페이지 편집 → 보기 전환에서 **HTML 보기** → 편집 영역 클릭 → `Ctrl+A` → `Ctrl+V` → **업데이트**
   - Blogger HTML 편집기가 CodeMirror라 60KB 넘는 내용을 타이핑으로 넣을 수 없다. 클립보드 붙여넣기를 쓴다.
4. 발행 후 실제 페이지에서 계산·안전 진단·모바일 화면을 확인한다.

`build_blogger.py` 가 하는 일 (그냥 `embed.html`을 붙여넣으면 깨지는 이유):

- 모든 CSS 선택자에 `#pcc-app` 접두사를 붙여 블로그 테마 CSS와 서로 침범하지 않게 한다(`body`/`:root` → `#pcc-app`, `html` 규칙은 버림).
- **Blogger는 `<style>`·`<script>` 안의 비ASCII 문자를 `&#183;` 같은 HTML 엔티티로 바꿔 저장한다.** 마크업에서는 브라우저가 다시 해석하지만 스크립트·스타일 안에서는 글자 그대로 남아 화면에 `&#183;`이 보인다. 그래서 CSS는 `\25BE` 같은 CSS 이스케이프로, JS는 `\uXXXX` 로 미리 바꿔 둔다. (이 방어가 없으면 `멀티탭 안전 &#183; 9.1A`, `content: "&#9662;"` 처럼 깨진다.)

> Blogger는 `<style>`·`<script>`를 허용하지만, 게시물이 아닌 **페이지**로 만드는 편이 레이아웃이 깔끔합니다.

### C-2. 파일 하나로 배포

`embed.html` 하나만 올려도 동작합니다(파일명을 `index.html`로 바꿔 사용).

## 수익화 자리 채우는 법

- 광고: `index.html`의 `<div class="ad-slot" data-slot="ad-1">` 안에 애드센스 스크립트·ins 태그를 넣습니다.
- 제휴(2026-11-25 적용 완료, 쿠팡 파트너스 단축 URL):
  - `affiliate-1` — 파워존 4000W 고용량 웨이브 개별스위치 과부하차단 4구 멀티탭 · `https://link.coupang.com/a/iW6HMwDHRA`
  - `affiliate-2` — 티피링크 16A 에너지 모니터링 IoT 스마트 Wi-Fi 플러그 · `https://link.coupang.com/a/iW6CYT26jk`
  - 링크를 바꿀 때는 `href`에 새 단축 URL을 넣고 `target="_blank" rel="noopener sponsored"`를 유지합니다.
  - 제휴 영역 아래 `.affiliate-disclosure` 문구(쿠팡 파트너스 대가성 고지)는 빼지 않습니다.
- 문의·안내 문구는 `blog-card` 블록을 수정합니다.

## 계산하지 않는 것 (한계)

- 복지할인, 대가족·출산가구 할인, TV수신료(2,500원), 연체료
- 검침일이 월초가 아닐 때의 두 달 계절 안분
- 아파트 단지 계약(고압) 세대별 평균사용량 배분 방식
- 대기전력, 가전 효율 등급, 인버터 운전에 따른 실제 소비 패턴

화면 하단에 이 한계를 고지하고 있습니다.
