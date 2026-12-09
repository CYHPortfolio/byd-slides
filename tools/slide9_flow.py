"""9번 슬라이드(오프라인 팝업 및 프로모션)를 순서가 보이는 4단계 카드 구조로 바꾼다.
사용: python slide9_flow.py index.html   (여러 번 실행해도 한 번만 적용)
 STEP 1 배터리 체험 → STEP 2 실차 체험 → STEP 3 유지비 계산 → STEP 4 상품 수령
 남기는 요소: 배경(Picture 2), 제목 그림(Picture 5), 챕터 표시(TextBox 26, 27), 부제(TextBox 28)
"""
import re, sys

CARD_W, CARD_H, GAP = 270, 350, 80
X0 = (1440 - (4 * CARD_W + 3 * GAP)) // 2      # 왼쪽 시작 x
Y0 = 290                                        # 카드 위쪽 y

STEPS = [  # 제목, 설명(줄바꿈 <br>), 강조색, 아이콘
    ('배터리 체험', '배터리 기술을<br>직접 보고 확인', '#a58bff', 'battery'),
    ('실차 체험', '실내 소음 측정<br>적재 시뮬레이션', '#4c94ff', 'car'),
    ('유지비 계산', '주행 패턴으로<br>유지비 비교', '#60d9ff', 'calc'),
    ('상품 수령', '에코백 · 물티슈 증정', '#7cfac4', 'gift'),
]

ICONS = {   # 48x48 선 아이콘 (흰색)
    'battery': '<rect x="5" y="15" width="32" height="18" rx="3.5"/><rect x="38.5" y="21" width="3.5" height="6" rx="1" fill="#fff" stroke="none"/>'
               '<path d="M22.5 18l-5.5 7.5h5.5l-2 6 7.5-9h-5.5l2-4.5z"/>',
    'car': '<path d="M7 30v-6.5l4.2-8.5h25.6l4.2 8.5V30z"/><path d="M7 23.5h34"/><path d="M13.5 15v8.5M34.5 15v8.5" opacity=".0"/>'
           '<circle cx="14" cy="31.5" r="3.6" fill="#0b0f14"/><circle cx="34" cy="31.5" r="3.6" fill="#0b0f14"/>'
           '<path d="M10.5 27.2h2.5M35 27.2h2.5"/>',
    'calc': '<rect x="10" y="5.5" width="28" height="37" rx="4"/><rect x="15" y="11" width="18" height="8" rx="1.5"/>'
            '<circle cx="17.5" cy="26" r="1.7" fill="#fff" stroke="none"/><circle cx="24" cy="26" r="1.7" fill="#fff" stroke="none"/><circle cx="30.5" cy="26" r="1.7" fill="#fff" stroke="none"/>'
            '<circle cx="17.5" cy="32" r="1.7" fill="#fff" stroke="none"/><circle cx="24" cy="32" r="1.7" fill="#fff" stroke="none"/><circle cx="30.5" cy="32" r="1.7" fill="#fff" stroke="none"/>'
            '<circle cx="17.5" cy="38" r="1.7" fill="#fff" stroke="none"/><circle cx="24" cy="38" r="1.7" fill="#fff" stroke="none"/><circle cx="30.5" cy="38" r="1.7" fill="#fff" stroke="none"/>',
    'gift': '<rect x="8" y="21" width="32" height="19" rx="2"/><rect x="6" y="14.5" width="36" height="6.5" rx="2"/><path d="M24 14.5V40"/>'
            '<path d="M24 14.5c-2-6.5-10.5-6-8.5-1 1.2 3 8.5 1 8.5 1zM24 14.5c2-6.5 10.5-6 8.5-1-1.2 3-8.5 1-8.5 1z"/>',
}


def build():
    out = []
    for k, (title, desc, col, ic) in enumerate(STEPS):
        x = X0 + k * (CARD_W + GAP)
        out.append(
            '<div class="el s9card" data-step9="%d" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-color:%s55;">'
            '<div class="s9n" style="color:%s">STEP %d</div>'
            '<div class="s9ic" style="border-color:%s"><svg viewBox="0 0 48 48" width="50" height="50" fill="none" stroke="#fff" stroke-width="2.4" '
            'stroke-linecap="round" stroke-linejoin="round">%s</svg></div>'
            '<div class="s9t" style="color:%s">%s</div><div class="s9d">%s</div></div>'
            % (k + 1, x, Y0, CARD_W, CARD_H, col, col, k + 1, col, ICONS[ic], col, title, desc))
    # 카드 사이 화살표 (그라데이션)
    defs, arrows = [], []
    for k in range(3):
        x1 = X0 + k * (CARD_W + GAP) + CARD_W + 10
        x2 = x1 + GAP - 20
        y = Y0 + 124
        defs.append('<linearGradient id="s9g%d" gradientUnits="userSpaceOnUse" x1="%d" x2="%d" y1="0" y2="0"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
                    % (k, x1, x2, STEPS[k][2], STEPS[k + 1][2]))
        arrows.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="url(#s9g%d)" stroke-width="3" stroke-linecap="round"/>'
                      '<path d="M%d %d l-9 -7 M%d %d l-9 7" stroke="%s" stroke-width="3" stroke-linecap="round" fill="none"/>'
                      % (x1, y, x2, y, k, x2, y, x2, y, STEPS[k + 1][2]))
    svg = ('<svg class="el s9arrows" data-flow9="1" style="left:0px;top:0px;width:1440px;height:810px;pointer-events:none" viewBox="0 0 1440 810">'
           '<defs>%s</defs>%s</svg>' % (''.join(defs), ''.join(arrows)))
    return svg + '\n' + '\n'.join(out) + '\n'


CSS = (".s9card{border:1.5px solid;border-radius:24px;background:rgba(255,255,255,.045);backdrop-filter:blur(2px);"
       "display:flex;flex-direction:column;align-items:center;padding-top:26px;text-align:center}\n"
       ".s9n{font-size:17px;font-weight:300;letter-spacing:3px}\n"
       ".s9ic{margin-top:20px;width:98px;height:98px;border:2px solid;border-radius:50%;background:#0b0f14;display:flex;align-items:center;justify-content:center}\n"
       ".s9t{margin-top:30px;font-size:25px;font-weight:500}\n"
       ".s9d{margin-top:16px;font-size:19.5px;font-weight:300;line-height:1.55;color:rgba(255,255,255,.82)}\n")


def patch(s):
    if 'data-flow9="1"' in s:
        return s
    i = s.index('<section class="slide" id="s9"')
    j = s.index('</section>', i)
    sec = s[i:j]
    head = sec[:sec.index('>') + 1]
    keep = {}
    for m in re.finditer(r'<(?:img|div) [^\n]*(?:\n(?!<(?:img|div) )[^\n]*)*', sec[len(head):]):
        blk = m.group(0)
        name = re.search(r'data-name="([^"]*)"', blk).group(1)
        if name in ('Picture 2', 'Picture 5', 'TextBox 26', 'TextBox 27', 'TextBox 28'):
            keep[name] = blk.rstrip() + '\n'
    new = head + '\n' + keep['Picture 2'] + keep['Picture 5'] + build() + keep['TextBox 28'] + keep['TextBox 26'] + keep['TextBox 27']
    s = s[:i] + new + s[j:]
    return s.replace('#strip{position:fixed', CSS + '#strip{position:fixed', 1)


if __name__ == '__main__':
    p = sys.argv[1]
    t = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(patch(t))
    print('ok')
