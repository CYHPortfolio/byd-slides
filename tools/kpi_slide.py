"""KPI 측정 흐름 슬라이드(s12): 통짜 그림(kpi_flow.png)을 HTML 상자로 다시 만들어 열 단위로 차례로 등장시킨다.
사용: python kpi_slide.py index.html   (여러 번 실행해도 한 번만 적용)
 - 열1 ① / 열2 ② / 열3 ③·⑥ / 열4 ④·⑦ / 열5 ⑤·⑧ 순서, 같은 열은 동시에 등장 (슬라이드에 들어올 때 자동 재생)
 - 이어서 하단 띠와 안내 문구는 처음부터 고정. 좌표는 원본 그림(1920x1080)을 0.75배한 값
 - '다음'을 한 번 누르면 랜딩 페이지 QR 코드 화면이 나온다
"""
import sys

FONT = "font-family:Pretendard,'Malgun Gothic',sans-serif;"
BLUE = ('#0d1526', '#3b6fd1', '#5aa9ff')
GREEN = ('#0b1c1c', '#4d9f96', '#5fe3c8')
ORANGE = ('#23180a', '#c88a4d', '#ffa94d')
XS = [60, 330, 600, 870, 1140]
Y1, Y2 = 210, 442
STEP, T0 = 0.22, 0.15

# (열, 행, 색, 제목, 이벤트, 큰 숫자, 설명)
BOXES = [
    (0, 0, BLUE, '① 광고 클릭', 'UTM', 'CTR 3~5%', ''),
    (1, 0, BLUE, '② 랜딩 방문', 'page_view', '150,000명', '도전 목표'),
    (2, 0, BLUE, '③ CTA 클릭', 'click_cta', '클릭률 10%', '시승·팝업 버튼 각각'),
    (3, 0, BLUE, '④ 폼 작성 시작', 'form_start', '시작률 25%', '시승 클릭 중'),
    (4, 0, GREEN, '⑤ 온라인 시승 신청', 'generate_lead', '750명', '작성 시작의 20%'),
    (2, 1, BLUE, '⑥ 팝업 예약 완료', 'reserve_popup', '4,500명', '랜딩의 3%'),
    (3, 1, ORANGE, '⑦ 팝업 방문', '현장 기록', '6,500명', '예약 2,700 + 예약 없음 3,800'),
    (4, 1, GREEN, '⑧ 현장 시승 신청', '현장 기록', '195명', '방문의 3% · 완주 2,730명'),
]


CSS2 = """
.kp .qr-title,.kp .qr-subt,.kp .qr-card,.kp .qr-url{position:absolute;opacity:0;pointer-events:none}
.kp .qr-title,.kp .qr-subt,.kp .qr-url{left:0;width:1440px;text-align:center}
.kp .qr-title{top:84px;font-size:50px;font-weight:700;color:#4aa3e6;line-height:60px}
.kp .qr-subt{top:150px;font-size:26px;font-weight:300}
.kp .qr-card{left:490px;top:220px;width:460px;height:460px;border-radius:24px;background:#fff;padding:10px;box-sizing:border-box;box-shadow:0 20px 60px rgba(0,0,0,.5)}
.kp .qr-card img{display:block;width:100%;height:100%}
.kp .qr-url{top:706px;font-size:22px;color:#bfe0ff;letter-spacing:.3px}
/* QR 화면 (다음 한 번) */
.slide[data-hl="1"] .kp .kp-box,.slide[data-hl="1"] .kp .kp-arr{animation:none;opacity:0;transition:opacity .25s}
.slide[data-hl="1"] .kp .kp-bar,.slide[data-hl="1"] .kp .kp-title,.slide[data-hl="1"] .kp .kp-subt,.slide[data-hl="1"] .kp .kp-note{opacity:0;transition:opacity .25s}
.slide[data-hl="1"] .kp .qr-title,.slide[data-hl="1"] .kp .qr-subt,.slide[data-hl="1"] .kp .qr-url{opacity:1;transition:opacity .35s ease .2s}
.slide[data-hl="1"] .kp .qr-card{pointer-events:auto;cursor:pointer;opacity:1;animation:kpPop .35s cubic-bezier(.2,.8,.3,1.25) .2s both}
@media (prefers-reduced-motion:reduce){.slide[data-hl="1"] .kp *{transition:none!important;animation:none!important}}
"""


def d(col):
    return f'--d:{T0 + col * STEP:.2f}s'


def box(col, row, c, title, ev, big, sub):
    bg, bd, tc = c
    x, y = XS[col], (Y1 if row == 0 else Y2)
    return (f'<div class="kp-box" style="left:{x}px;top:{y}px;background:{bg};border-color:{bd};{d(col)}">'
            f'<div class="kp-t" style="color:{tc}">{title}</div><div class="kp-pill">{ev}</div>'
            f'<div class="kp-big">{big}</div><div class="kp-sub">{sub}</div></div>')


def harrow(col, row):  # col 칸 왼쪽의 화살표
    y = (Y1 if row == 0 else Y2) + 82
    return (f'<svg class="kp-arr" style="left:{XS[col] - 30}px;top:{y - 12}px;{d(col)}" width="30" height="24" viewBox="0 0 30 24">'
            '<path d="M4 3 L26 12 L4 21 z" fill="#9aa0a6"/></svg>')


def varrow(col):
    return (f'<svg class="kp-arr" style="left:{XS[col] + 120 - 12}px;top:{Y1 + 165 + 8}px;{d(col)}" width="24" height="56" viewBox="0 0 24 56">'
            '<path d="M12 0 V38" stroke="#9aa0a6" stroke-width="2.5"/><path d="M2 36 L12 54 L22 36 z" fill="#9aa0a6"/></svg>')


CSS = f""".kp{{position:absolute;left:0;top:0;width:1440px;height:810px;{FONT}color:#fff}}
.kp .kp-box{{position:absolute;width:240px;height:165px;box-sizing:border-box;border:1.5px solid;border-radius:12px;text-align:center}}
.kp .kp-t{{margin-top:12px;font-size:19px;font-weight:600;line-height:28px}}
.kp .kp-pill{{display:inline-block;margin-top:8px;padding:0 14px;height:27px;line-height:27px;border-radius:14px;background:#25272c;font-size:15.5px;color:#d3d6db}}
.kp .kp-big{{margin-top:11px;font-size:31px;font-weight:700;line-height:40px}}
.kp .kp-sub{{margin-top:3px;font-size:15.5px;color:#aab0b8}}
.kp .kp-big:last-child,.kp .kp-big:has(+ .kp-sub:empty){{margin-top:23px}}
.kp .kp-arr{{position:absolute}}
.kp .kp-bar{{position:absolute;left:60px;top:652px;width:1320px;height:75px;box-sizing:border-box;border:1.5px solid #3b6fd1;border-radius:12px;background:#0d1526;display:flex;align-items:center;justify-content:space-around;font-size:24px;font-weight:300;color:#4ea6ff}}
.kp .kp-bar i{{font-style:normal;color:#9aa0a6;font-size:26px}}
.kp .kp-note{{position:absolute;left:0;top:764px;width:1440px;text-align:center;font-size:17px;color:#8a8f96}}
.kp .kp-title{{position:absolute;left:0;top:84px;width:1440px;text-align:center;font-size:50px;font-weight:700;color:#4aa3e6;line-height:60px}}
.kp .kp-subt{{position:absolute;left:0;top:150px;width:1440px;text-align:center;font-size:26px;font-weight:300;color:#fff}}
.kp .kp-tag{{position:absolute;left:22px;top:37px;font-size:16px;font-weight:300}}
.kp .kp-brand{{position:absolute;left:8px;top:70px;width:318px;text-align:center;font-size:17.41px;font-weight:300;letter-spacing:8px;color:rgba(255,255,255,.59)}}
.slide.active .kp .kp-box,.slide.active .kp .kp-arr{{animation:kpPop .28s cubic-bezier(.2,.8,.3,1.25) both;animation-delay:var(--d)}}
@keyframes kpPop{{from{{opacity:0;transform:translateY(12px) scale(.94)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{.slide.active .kp .kp-box,.slide.active .kp .kp-arr{{animation:none}}}}
"""


BG = ('<img class="el pic" data-name="Picture 2" style="left:-1.0px;top:-1.0px;width:1442.0px;height:812.0px;" '
      'src="assets/image93.png" alt="" draggable="false">' + chr(10))  # 12번과 같은 배경


# 2차 화면: 랜딩 페이지 QR (그림: overrides/landing_qr.png)
LANDING_URL = 'https://kjhyun0412.github.io/BYD/'


def build2():
    return '\n'.join([
        '<div class="qr-title">랜딩 페이지</div><div class="qr-subt">QR 코드를 스캔해 직접 둘러보세요</div>',
        '<a class="qr-card" href="%s" target="_blank" rel="noopener" onclick="event.stopPropagation()"><img src="assets/landing_qr.png" alt="랜딩 페이지 QR 코드" draggable="false"></a>' % LANDING_URL,
        '<div class="qr-url">%s</div>' % LANDING_URL.replace('https://', '').rstrip('/'),
    ])


def build():
    h = ['<div class="kp" data-name="KPI 흐름">',
         '<div class="kp-tag">04</div><div class="kp-brand">Behind Your Drive</div>',
         '<div class="kp-title">KPI 측정 흐름</div><div class="kp-subt">광고부터 시승 신청까지 · 시승 신청 합계 945명</div>']
    for col, row, c, *r in BOXES:
        b = box(col, row, c, *r)
        h.append(b)
    for col in (1, 2, 3, 4):
        h.append(harrow(col, 0))
    h.append(varrow(2))
    for col in (3, 4):
        h.append(harrow(col, 1))
    h.append('<div class="kp-bar"><span>Amplitude · 버튼·폼 이벤트 수집</span><i>→</i><span>Amplitude · 전환·이탈 흐름 분석</span><i>→</i><span>대시보드 · 목표와 비교</span></div>')
    h.append(build2())
    h.append('<div class="kp-note">※ 목표는 추정입니다. 랜딩에 Amplitude 코드를 심어 두었고, 이벤트는 설계안입니다.</div></div>')
    return '\n'.join(h)


def patch(s):
    if 'class="kp"' in s:
        return s
    i = s.index('<section class="slide" id="s12"')
    a = s.index('<img', i)
    b = s.index('>', a) + 1
    assert 'kpi_flow.png' in s[a:b]
    head = s[i:a].replace('<section class="slide" id="s12"', '<section class="slide" id="s12" data-steps="1"', 1)
    s, a, b = s[:i] + head + s[a:], a + len(head) - (a - i), b + len(head) - (a - i)
    return s[:a] + BG + '<style>\n' + CSS + CSS2 + '</style>\n' + build() + '\n' + s[b:]


if __name__ == '__main__':
    p = sys.argv[1]
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = patch(raw.replace('\r\n', '\n'))
    open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))
    print('ok')
