"""토스(앱인토스)용 번들 만들기: ../index.html 을 복사하면서 외부 결제(PortOne) 흔적을 지우고
토스 앱 안에서는 결제 대신 안내만 보여주도록 바꿔 dist/ 에 넣는다. (실행: npm run build)"""
import re, shutil, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = pathlib.Path(__file__).resolve().parent / "dist"

def must(s, old, new, count=1):
    if old not in s:
        sys.exit(f"[build.py] 찾을 수 없음: {old[:60]}")
    return s.replace(old, new, count)

s = (ROOT / "index.html").read_text(encoding="utf-8")

# 1) PortOne SDK 로드 블록 제거 + 토스 모드 표시
s = re.sub(r'<!-- 포트원 V2 SDK -->.*?</script>\s*<script>.*?</script>',
           '<script>window.FA_TOSS = true; window.PayMod = null;</script>'
           '<style>/* 토스 앱 안: 앱 설치 안내·구글/카카오 로그인(웹뷰에서 동작 안 함) 숨김 */'
           '#pwaBanner,#pwaGuide,.g-btn,.k-btn,#social-signup-hint,.card:has(> .g-btn){display:none!important}</style>', s, count=1, flags=re.S)
# 2) 동적 import 제거
s = s.replace('import("https://cdn.portone.io/v2/browser-sdk.esm.js")', 'Promise.reject(new Error("unavailable"))')
# 3) 결제 진입점: 토스 앱에서는 안내만
GUARD = 'if (window.FA_TOSS) { alertError("토스 앱에서는 구독 결제를 준비 중이에요."); return; }\n  '
s = must(s, 'async function startSubscription() {\n  ', 'async function startSubscription() {\n  ' + GUARD)
s = must(s, 'async function executePayment(pkgId, fromModal) {\n  ', 'async function executePayment(pkgId, fromModal) {\n  ' + GUARD)
# 4) 남은 식별자·키·문구에서 외부 PG 이름 제거
s = re.sub(r'"(store|channel-key)-[0-9a-f-]{20,}"', '""', s)
s = s.replace("(PortOne)", "").replace("PORTONE_", "PAY_").replace("ensurePortOne", "ensurePayMod").replace("PortOne", "PayMod")
left = re.findall(r'portone|iamport|tosspayments', s, flags=re.I)
if left:
    sys.exit(f"[build.py] 외부 결제 흔적이 남아 있음: {set(left)}")

if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()
(DIST / "index.html").write_text(s, encoding="utf-8")
for f in ["manifest.webmanifest", "og-image.png", "print-guide.jpg"]:
    shutil.copy(ROOT / f, DIST / f)
for d in ["brand", "icons"]:
    shutil.copytree(ROOT / d, DIST / d)
print("[build.py] dist/ 준비 완료")
