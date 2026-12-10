"""8번 슬라이드 문구 수정 + 9번 뒤에 '팝업 리플렛'(앞면/뒷면 전환) 슬라이드를 끼워 넣는다.
사용: python leaflet_slide.py index.html   (여러 번 실행해도 한 번만 적용)
 - 8번: '숏폼을 만들지 않은 이유' 라벨(그림에 박혀 있음)을 같은 색 알약으로 덮어 새 문구로 교체
 - 리플렛: 앞면/뒷면 이미지를 겹쳐 두고 버튼(.fnbtn, 퍼널 슬라이드와 같은 스타일/동작)으로 전환
 - 이미지는 tools/overrides/leaflet_front.png, leaflet_back.png 를 assets/ 로 복사
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))

PILL = ('<div class="el s8pill" data-name="Pill short" style="left:120.6px;top:525.2px;height:38.6px;padding:0 24px;'
        'border-radius:20px;background:#96969b;color:#1c1c1e;font-family:Pretendard,\'Malgun Gothic\',sans-serif;'
        'font-weight:600;font-size:21px;line-height:38.6px;white-space:nowrap;">'
        '숏폼 형태의 광고 수단을 쓰지 않은 이유 (Ex. 인스타그램, 틱톡 등)</div>\n')

CSS = """.lfimg{position:absolute;left:339px;top:262px;width:762px;height:539px;border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.55);transition:opacity .45s ease,transform .45s ease}
#sL[data-mode="front"] .lfimg.back,#sL[data-mode="back"] .lfimg.front{opacity:0;transform:scale(.97);pointer-events:none}
.slide:not(.active) #sL .lfimg{transition:none}
"""


def patch8(s):
    if 's8pill' in s:
        return s
    i = s.index('<section class="slide" id="s8"')
    j = s.index('</section>', i)
    return s[:j] + PILL + s[j:]


def patchL(s):
    if 'id="sL"' in s:
        return s
    i = s.index('<section class="slide" id="s9"')
    j = s.index('</section>', i) + len('</section>')
    sec9 = s[i:j]
    blocks = {}
    for m in re.finditer(r'<(?:img|div) [^\n]*(?:\n(?!<(?:img|div) |<svg|</section>)[^\n]*)*', sec9):
        blk = re.split(r'<style|<script', m.group(0))[0]
        mm = re.search(r'data-name="([^"]*)"', blk)
        if mm and mm.group(1) in ('Picture 2', 'TextBox 26', 'TextBox 27'):
            blocks[mm.group(1)] = blk.rstrip() + '\n'
    title = ('<div class="el txt flowtitle" data-name="LeafletTitle" style="left:0px;top:92px;width:1440px;height:74px;justify-content:center;">'
             '<p style="text-align:center;line-height:1.2"><span style="font-family:Pretendard,\'Malgun Gothic\',sans-serif;'
             'font-weight:300;font-size:52px;background:linear-gradient(90deg,#5aa9ff,#62dcff);-webkit-background-clip:text;'
             'background-clip:text;color:transparent;">팝업 리플렛</span></p></div>')
    buttons = ('<div class="el fnbtn on" data-mode="front" style="left:570px;top:184px;height:44px;font-size:20px">앞면</div>'
               '<div class="el fnbtn" data-mode="back" style="left:730px;top:184px;height:44px;font-size:20px">뒷면</div>')
    imgs = ('<img class="lfimg back" src="assets/leaflet_back.png" alt="" draggable="false">'
            '<img class="lfimg front" src="assets/leaflet_front.png" alt="" draggable="false">')
    new = ('\n<section class="slide" id="sL" data-mode="front" style="background:#000000">\n' + blocks.get('Picture 2', '') + title + '\n'
           + buttons + '\n' + imgs + '\n' + blocks.get('TextBox 26', '') + blocks.get('TextBox 27', '') + '</section>')
    s = s[:j] + new + s[j:]
    s = s.replace('#strip{position:fixed', CSS + '#strip{position:fixed', 1)
    return s


def copy_imgs(index_path):
    assets = os.path.join(os.path.dirname(os.path.abspath(index_path)), 'assets')
    for n in ('leaflet_front.png', 'leaflet_back.png'):
        shutil.copy(os.path.join(HERE, 'overrides', n), os.path.join(assets, n))


STEP_JS = """<script>
/* 리플렛: '다음'을 누르면 앞면 → 뒷면, '이전'이면 다시 앞면 */
(function(){
  var sl=document.currentScript.closest('section');
  new MutationObserver(function(){
    var m=sl.dataset.hl==='1'?'back':'front';
    sl.dataset.mode=m;
    sl.querySelectorAll('.fnbtn').forEach(function(b){b.classList.toggle('on',b.dataset.mode===m)});
  }).observe(sl,{attributes:true,attributeFilter:['data-hl']});
})();
</script>
"""


def add_step(s):
    i = s.index('<section class="slide" id="sL"')
    j = s.index('</section>', i)
    sec = s[i:j]
    if 'data-steps' in sec:
        return s
    sec = sec.replace('id="sL"', 'id="sL" data-steps="1"', 1) + STEP_JS
    return s[:i] + sec + s[j:]


if __name__ == '__main__':
    p = sys.argv[1]
    t = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(add_step(patchL(patch8(t))))
    copy_imgs(p)
    print('ok')
