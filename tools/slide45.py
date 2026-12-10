"""4번·5번 슬라이드를 글씨 수정이 가능한 HTML로 다시 만든다.
사용: python slide45.py index.html   (여러 번 실행해도 한 번만 적용)

 4번: 3C·PESTEL 그림(Picture 4)을 HTML로 교체 — P를 '정책'으로, 3C 각 C의 의미(Customer/Company/Competitor) 추가
 5번: 카드 3장(배경 그림에 박혀 있던 것)을 HTML로 교체
      들어오면 카드가 하나씩 따다닥 나타나고, → 를 누를 때마다 1·2·3번 카드의 아래 문구가 차례로 나타남 (data-steps=3)
 5번 카드 사진은 tools/overrides/s5_photo1~3.jpg 를 assets/ 로 복사해서 사용
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))


# ───────────────────────── 4번: 3C + PESTEL ─────────────────────────
def t(x, y, text, size, weight=400, color='#fff', extra=''):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;transform:translate(-50%,-50%);white-space:nowrap;'
            f'font-size:{size}px;font-weight:{weight};color:{color};{extra}">{text}</div>')


def box(x, y, color, badge_bg, letter, title, l1, l2):
    cx = x + 125
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:250px;height:266px;box-sizing:border-box;'
            f'border:2.5px solid {color};border-radius:20px;background:rgba(255,255,255,.07)"></div>'
            f'<div style="position:absolute;left:{cx-40}px;top:{y+31}px;width:80px;height:80px;border-radius:50%;background:{badge_bg}"></div>'
            + t(cx, y + 71, letter, 42, 700, '#0b0b0b')
            + t(cx, y + 150, title, 32, 700)
            + t(cx, y + 194, l1, 22, 300, 'rgba(255,255,255,.92)')
            + t(cx, y + 225, l2, 22, 300, 'rgba(255,255,255,.92)'))


def build4():
    cap = 'rgba(255,255,255,.62)'
    inner = ''
    # 3C (오른쪽에 배치: 좌표는 왼쪽 기준으로 쓰고 통째로 옮긴다)
    inner += t(384, 32, '3C 분석', 38, 600, '#6ff0ff')
    inner += ('<svg style="position:absolute;left:0;top:0" width="800" height="695" viewBox="0 0 800 695">'
              '<circle cx="384" cy="251" r="175" fill="rgba(79,155,255,.28)" stroke="#4f9bff" stroke-width="3"/>'
              '<circle cx="509" cy="451" r="175" fill="rgba(125,250,200,.22)" stroke="#7dfac8" stroke-width="3"/>'
              '<circle cx="259" cy="451" r="175" fill="rgba(95,216,255,.26)" stroke="#5fd8ff" stroke-width="3"/></svg>')
    inner += t(384, 114, 'Customer', 19, 400, cap, 'letter-spacing:2px')
    inner += t(384, 158, '고객', 34, 700, '#9cc6ff') + t(384, 221, '충전·안전 불안', 25, 300)
    inner += t(535, 425, 'Company', 19, 400, cap, 'letter-spacing:2px')
    inner += t(535, 465, 'BYD', 34, 700, '#a6ffdc') + t(535, 508, '배터리·PHEV', 25, 300) + t(535, 543, '선입견은 약점', 25, 300)
    inner += t(219, 425, 'Competitor', 19, 400, cap, 'letter-spacing:2px')
    inner += t(219, 465, '경쟁사', 34, 700, '#9ae6ff') + t(219, 508, '투싼·스포티지', 25, 300) + t(219, 543, 'RAV4 PHEV', 25, 300)
    inner += t(384, 377, '기회', 22, 600)
    inner = '<div style="position:absolute;left:982px;top:0">' + inner + '</div>'
    # 구분선
    inner += '<div style="position:absolute;left:960px;top:35px;height:632px;border-left:1.5px dashed rgba(255,255,255,.28)"></div>'
    # PESTEL (왼쪽에 배치)
    inner += '<div style="position:absolute;left:-791px;top:0">'
    inner += t(1270, 32, 'PESTEL 분석', 38, 600, '#6ff0ff')
    inner += box(875, 93, '#4f9bff', '#4f9bff', 'P', '정책', '친환경차 정책', '보조금 기조')
    inner += box(1145, 93, '#5fd8ff', '#5fd8ff', 'E', '경제', '유가·유지비 부담', '가성비 중시')
    inner += box(1416, 93, '#7ff5ff', '#7ff5ff', 'S', '사회', '가족 중심 소비', '3040 장거리 수요')
    inner += box(875, 385, '#7dfac8', '#7dfac8', 'T', '기술', '배터리·PHEV', '기술 발전')
    inner += box(1145, 385, '#4fd6c4', '#4fd6c4', 'E', '환경', '탄소중립', '배출 규제')
    inner += box(1416, 385, '#66b3cf', '#66b3cf', 'L', '법률', '배터리 안전', '인증·규제')
    inner += '</div>'
    return ('<div class="el s4dia" data-name="3C PESTEL" style="left:67px;top:247px;width:1307px;height:521px;">'
            '<div style="position:absolute;left:0;top:0;width:1742px;height:695px;transform:scale(.7503);transform-origin:0 0;'
            "font-family:Pretendard,'Malgun Gothic',sans-serif;\">" + inner + '</div></div>')


def patch4(s):
    if 's4dia' in s:
        return s
    pat = re.compile(r'<img class="el pic" data-name="Picture 4"[^>]*src="assets/image38\.png"[^>]*>')
    assert pat.search(s), 'slide 4 picture not found'
    return pat.sub(lambda m: build4(), s, count=1)


# ───────────────────────── 5번: 문제 카드 3장 ─────────────────────────
CARDS = [  # 제목, 문제 문구, 대응 문구, 사진
    ('낯선 브랜드 선입견', '처음 보는 브랜드라 불안', '직접 보고 타 보는 체험', 's5_photo1.jpg'),
    ('배터리 안전성 우려', '충전·화재가 걱정된다', '배터리 기술 체험·설명', 's5_photo2.jpg'),
    ('충전·장거리 고민', '먼 길 충전이 부담된다', 'PHEV로 충전 걱정 해소', 's5_photo3.jpg'),
]
CARD_X = [120, 547, 975]
CARD_Y, CARD_W, CARD_H = 270, 376, 466

CSS5 = """
.c5{position:absolute;box-sizing:border-box;border:1.5px solid rgba(255,255,255,.17);border-radius:22px;
 background:linear-gradient(180deg,rgba(62,62,62,.9),rgba(34,34,34,.92));box-shadow:0 10px 30px rgba(0,0,0,.35);
 font-family:Pretendard,'Malgun Gothic',sans-serif;color:#fff}
.c5 img{position:absolute;left:12px;top:12px;width:350px;height:234px;border-radius:16px;object-fit:cover}
.c5 .h{position:absolute;left:0;width:100%;top:262px;text-align:center;font-size:30px;font-weight:600}
.c5 .ln{position:absolute;left:45px;width:284px;top:322px;height:1px;background:rgba(255,255,255,.2)}
.c5 .d{position:absolute;left:0;width:100%;top:344px;text-align:center;font-size:21px;font-weight:300;color:rgba(255,255,255,.9)}
.c5 .r{position:absolute;left:0;width:100%;top:392px;text-align:center;font-size:22px;font-weight:400;color:#6fe8ec;opacity:0;transform:translateY(8px);transition:opacity .45s ease,transform .45s ease}
.slide:not(.active) .c5 .r{opacity:1;transform:none;transition:none}
#s5[data-hl="1"] .c5.k1 .r,#s5[data-hl="2"] .c5.k1 .r,#s5[data-hl="3"] .c5.k1 .r,
#s5[data-hl="2"] .c5.k2 .r,#s5[data-hl="3"] .c5.k2 .r,#s5[data-hl="3"] .c5.k3 .r{opacity:1;transform:none}
.slide.active .c5{animation:c5in .32s cubic-bezier(.2,.8,.3,1) both}
.slide.active .c5.k1{animation-delay:.08s}.slide.active .c5.k2{animation-delay:.26s}.slide.active .c5.k3{animation-delay:.44s}
@keyframes c5in{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.slide.active .c5{animation:none}}
"""


def build5():
    out = ''
    for k, ((title, prob, resp, photo), x) in enumerate(zip(CARDS, CARD_X), 1):
        out += (f'<div class="c5 k{k}" data-name="Card {k}" style="left:{x}px;top:{CARD_Y}px;width:{CARD_W}px;height:{CARD_H}px;">'
                f'<img src="assets/{photo}" alt="" draggable="false"><div class="h">{title}</div><div class="ln"></div>'
                f'<div class="d">{prob}</div><div class="r">{resp}</div></div>\n')
    return out


def patch5(s):
    if 'class="c5 k1"' in s:
        return s
    i = s.index('<section class="slide" id="s5"')
    j = s.index('</section>', i)
    sec = s[i:j]
    sec2 = sec.replace('<section class="slide" id="s5" style=', '<section class="slide" id="s5" data-steps="3" style=', 1)
    # 카드가 박혀 있던 배경 그림 대신 같은 분위기의 빈 배경(4번과 동일)을 사용
    assert 'assets/image40.png' in sec2
    sec2 = sec2.replace('assets/image40.png', 'assets/image36.png', 1)
    sec2 = sec2.rstrip('\n') + '\n' + build5()
    s = s[:i] + sec2 + s[j:]
    s = s.replace('#strip{position:fixed', CSS5 + '#strip{position:fixed', 1)
    return s


def copy_photos(index_path):
    assets = os.path.join(os.path.dirname(os.path.abspath(index_path)), 'assets')
    for n in (1, 2, 3):
        src = os.path.join(HERE, 'overrides', f's5_photo{n}.jpg')
        if os.path.exists(src):
            shutil.copy(src, os.path.join(assets, f's5_photo{n}.jpg'))


if __name__ == '__main__':
    p = sys.argv[1]
    txt = open(p, encoding='utf-8').read()
    txt = patch5(patch4(txt))
    open(p, 'w', encoding='utf-8').write(txt)
    copy_photos(p)
    print('ok')
