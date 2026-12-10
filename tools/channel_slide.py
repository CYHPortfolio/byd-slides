"""채널 선정 이유 슬라이드(s8): 통짜 그림(image62.png)을 HTML 상자로 다시 만든다.
사용: python channel_slide.py index.html   (여러 번 실행해도 한 번만 적용, leaflet_slide.py 다음에 실행)
 - 옥외광고 문구 수정, 'AEO를 적용하지 않은 이유' 항목 제거 (남은 4개를 세로 가운데로)
 - 아이콘은 tools/overrides/channel_icon1~3.png 를 assets/ 로 복사
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))

CHANNELS = [
    ('유튜브 (롱폼)', '3040 세대가 자주 접하는 플랫폼이고, 영상과 랜딩 페이지 주소를 동시에 제공할 수 있습니다.'),
    ('팝업', '직접 경험해 보라는 캠페인 취지와 맞고, 가족을 테마로 해 가족끼리 나들이 삼아 와서 함께 경험하라는 의미를 담았습니다.'),
    ('옥외광고 (엘리베이터)', '매일 아파트 엘리베이터에서 QR과 함께 노출되어, 가족 단위로 사는 3040에게 캠페인을 자연스럽게 알릴 수 있습니다.'),
]

CSS = """#s8 .ch{position:absolute;left:0;top:0;width:1440px;height:810px;font-family:Pretendard,'Malgun Gothic',sans-serif;color:#fff}
#s8 .ch-box{position:absolute;left:121px;width:1199px;height:95px;box-sizing:border-box;border:1.5px solid #3461a8;border-radius:18px;background:#232326}
#s8 .ch-box img{position:absolute;left:25px;top:4px;width:85px;height:85px}
#s8 .ch-box b{position:absolute;left:134px;top:13px;font-size:24px;font-weight:700;line-height:30px;white-space:nowrap}
#s8 .ch-box span{position:absolute;left:134px;top:49px;font-size:18.5px;color:#d6d6d9;line-height:26px;white-space:nowrap}
#s8 .ch-why{position:absolute;left:121px;top:590px;width:1199px;height:121px;box-sizing:border-box;border:1.5px solid #55555a;border-radius:18px;background:#1b1b1d}
#s8 .ch-pill{position:absolute;left:121px;top:590px;height:39px;padding:0 24px;border-radius:20px;background:#96969b;color:#1c1c1e;font-size:20px;font-weight:600;line-height:39px;white-space:nowrap}
#s8 .ch-body{position:absolute;left:151px;top:638px;font-size:19.5px;line-height:31.5px;white-space:nowrap}
"""


def build():
    h = ['<!-- s8pill 대체: 채널 선정 이유 -->', '<style>\n' + CSS + '</style>', '<div class="ch" data-name="채널 선정 이유">']
    for n, (title, desc) in enumerate(CHANNELS):
        h.append(f'<div class="ch-box" style="top:{264 + n * 104}px"><img src="assets/channel_icon{n + 1}.png" alt="" draggable="false">'
                 f'<b>{title}</b><span>{desc}</span></div>')
    h.append('<div class="ch-why"></div><div class="ch-pill">숏폼 형태의 광고 수단을 쓰지 않은 이유 (Ex. 인스타그램, 틱톡 등)</div>')
    h.append('<div class="ch-body">숏폼은 정보 전달보다는 관심 유도에 더 적합하다고 판단했습니다.<br>'
             '우리의 목적은 대상에게 Sealion 6 DM-i가 왜 적합한지 설명하는 것이기 때문에 롱폼을 선택했습니다.</div></div>')
    return '\n'.join(h) + '\n'


def patch(s):
    if 'class="ch"' in s:
        return s
    i = s.index('<section class="slide" id="s8"')
    j = s.index('</section>', i)
    sec = s[i:j]
    sec, n = re.subn(r'<img[^>]*src="assets/image62\.png"[^>]*>\n', '', sec)
    assert n == 1
    sec = re.sub(r'<div class="el s8pill".*?</div>\n', '', sec)
    sec = sec.replace('style="background:#080808">', 'style="background:linear-gradient(180deg,#1d1d1f,#0c0c0e)">', 1)
    return s[:i] + sec + build() + s[j:]


if __name__ == '__main__':
    p = sys.argv[1]
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = patch(raw.replace('\r\n', '\n'))
    open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))
    assets = os.path.join(os.path.dirname(os.path.abspath(p)), 'assets')
    for n in (1, 2, 3):
        f = 'channel_icon%d.png' % n
        shutil.copy(os.path.join(HERE, 'overrides', f), os.path.join(assets, f))
    print('ok')
