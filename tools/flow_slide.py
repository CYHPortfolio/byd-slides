"""14번째 슬라이드(목표 지표와 퍼널, id=s15)를 '캠페인 흐름' 다이어그램으로 교체한다.
사용: python flow_slide.py index.html   (여러 번 실행해도 한 번만 적용)
참고 이미지: 랜딩 방문 → (온라인 시승 신청 | 팝업 예약) → 팝업 방문 → (현장 시승 신청 | 스탬프) → 시승 신청 합계 / 캠페인 완료
"""
import re, sys

SX, SY = 1.3, 1.5          # 참고 이미지 좌표 -> 슬라이드(1440x810) 좌표 배율
OX, OY = 720 - 519 * SX, 450 - 217 * SY

def X(x): return round(OX + x * SX, 1)
def Y(y): return round(OY + y * SY, 1)

# (id, 이름, 인원, 참고이미지 x1,y1,x2,y2, 색)
NODES = [
    ('land',  '랜딩 방문',          '150,000명', 16, 140, 120, 200, 'blue'),
    ('online', '온라인 시승 신청',   '750명',     364, 97, 497, 157, 'blue'),
    ('resv',  '팝업 예약',          '4,500명',   212, 182, 302, 242, 'blue'),
    ('walk',  '예약 없는 현장 방문', '3,800명',   183, 277, 333, 337, 'orange'),
    ('popup', '팝업 방문',          '6,500명',   528, 229, 620, 290, 'blue'),
    ('onsite', '현장 시승 신청',    '195명',     685, 180, 807, 240, 'blue'),
    ('stamp', '스탬프 1개 이상',    '4,550명',   682, 277, 808, 337, 'blue'),
    ('total', '시승 신청 합계',     '945명',     898, 140, 1018, 200, 'green'),
    ('done',  '캠페인 완료 (4개 완주)', '2,730명', 855, 277, 1040, 337, 'purple'),
]
COLORS = {  # 채움, 테두리
    'blue':   ('rgba(60,120,255,.14)', '#4a9eff'),
    'green':  ('rgba(46,204,113,.16)', '#3ddc84'),
    'orange': ('rgba(255,159,64,.16)', '#ff9f40'),
    'purple': ('rgba(140,100,255,.20)', '#a58bff'),
}
# 화살표: 참고 이미지 좌표 (시작 x,y -> 끝 x,y)
EDGES = [
    (120, 162, 364, 133), (120, 183, 212, 203), (497, 131, 898, 166),
    (302, 218, 528, 252), (333, 297, 528, 268), (620, 245, 685, 225),
    (608, 290, 682, 310), (807, 200, 898, 182), (808, 307, 855, 307),
]


def build():
    parts = []
    for x1, y1, x2, y2 in EDGES:
        parts.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="rgba(255,255,255,.55)" stroke-width="2.4" marker-end="url(#arr)"/>'
                     % (X(x1), Y(y1), X(x2 - 2), Y(y2)))
    for nid, name, num, a, b, c, d, col in NODES:
        fill, stroke = COLORS[col]
        x, y, w, h = X(a), Y(b), round((c - a) * SX, 1), round((d - b) * SY * 0.95, 1)
        cx = round(x + w / 2, 1)
        parts.append(
            '<g data-node="%s"><rect x="%s" y="%s" width="%s" height="%s" rx="20" fill="%s" stroke="%s" stroke-width="2"/>'
            '<text x="%s" y="%s" text-anchor="middle" font-size="21" font-weight="400" fill="rgba(255,255,255,.95)">%s</text>'
            '<text x="%s" y="%s" text-anchor="middle" font-size="22" font-weight="500" fill="#ffffff">%s</text></g>'
            % (nid, x, y, w, h, fill, stroke, cx, round(y + h / 2 - 5, 1), name, cx, round(y + h / 2 + 24, 1), num))
    # 화살표 라벨 (팝업 예약 -> 팝업 방문)
    parts.append('<text x="%s" y="%s" text-anchor="middle" font-size="19" font-weight="300" fill="rgba(255,255,255,.78)">예약 방문 2,700명</text>'
                 % (X(430), Y(218)))
    svg = ('<svg class="el flow" data-flow="1" style="left:0px;top:0px;width:1440px;height:810px;" viewBox="0 0 1440 810" '
           'font-family="Pretendard,\'Malgun Gothic\',sans-serif">'
           '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" fill="rgba(255,255,255,.7)"/></marker></defs>' + ''.join(parts) + '</svg>')
    title = ('<div class="el txt flowtitle" data-name="FlowTitle" style="left:0px;top:92px;width:1440px;height:74px;justify-content:center;">'
             '<p style="text-align:center;line-height:1.2"><span style="font-family:Pretendard,\'Malgun Gothic\',sans-serif;'
             'font-weight:300;font-size:52px;background:linear-gradient(90deg,#5aa9ff,#62dcff);-webkit-background-clip:text;'
             'background-clip:text;color:transparent;">캠페인 흐름</span></p></div>')
    return title + '\n' + svg + '\n'


def patch(s):
    if 'data-flow="1"' in s:
        return s
    i = s.index('<section class="slide" id="s15"')
    j = s.index('</section>', i)
    sec = s[i:j]
    head = sec[:sec.index('>') + 1]
    # 남길 요소: 배경(Picture 2), 챕터 표시(TextBox 26 '04', TextBox 27 'Behind Your Drive')
    keep = []
    for m in re.finditer(r'<(?:img|div) [^\n]*(?:\n(?!<(?:img|div) )[^\n]*)*', sec[len(head):]):
        blk = m.group(0)
        name = re.search(r'data-name="([^"]*)"', blk).group(1)
        if name in ('Picture 2', 'TextBox 26', 'TextBox 27'):
            keep.append(blk.rstrip() + '\n')
    new = head + '\n' + keep[0] + build() + ''.join(keep[1:])
    return s[:i] + new + s[j:]


if __name__ == '__main__':
    p = sys.argv[1]
    t = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(patch(t))
    print('ok')
