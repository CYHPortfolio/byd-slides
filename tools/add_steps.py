"""index.html에 '단계별 등장' 기능을 덧붙인다 (여러 번 실행해도 한 번만 적용).
사용: python add_steps.py index.html
 - 3·6번 슬라이드: 빈 원 → 다음(→) 누를 때마다 원이 하나씩 채워지고 이전 원은 비워짐 (대상 슬라이드는 STEP_SLIDES)
"""
import re, sys

STEP_SLIDES = [3, 6]   # 단계별 등장을 넣을 슬라이드 번호 (원 4개 + 글자 상자 9~16 구조)
CIRCLES = [(195, 279), (453, 279), (710, 278), (966, 279)]   # 원 x좌표, 지름 (top은 354)

CSS = (".stepfill{opacity:0;transition:opacity .5s ease}.stepfill.on{opacity:1}\n"
       "[data-stext] span{transition:color .5s ease}[data-stext].on span{color:rgba(0,0,0,.92)!important}\n")

JS = """let step=0;
const stepsOf=i=>+all[i].dataset.steps||0;
function applyStep(){const e=all[cur];e.querySelectorAll('[data-fill]').forEach(x=>x.classList.toggle('on',+x.dataset.fill===step));e.querySelectorAll('[data-stext]').forEach(x=>x.classList.toggle('on',+x.dataset.stext===step))}
function go(n,back){_go(n);step=back?stepsOf(cur):0;applyStep()}
function next(){if(step<stepsOf(cur)){step++;applyStep()}else go(cur+1)}
function prev(){if(step>0){step--;applyStep()}else go(cur-1,true)}
"""


def patch_slide(s, n):
    i = s.index('<section class="slide" id="s%d"' % n)
    j = s.index('</section>', i)
    sec = s[i:j]
    if 'data-steps=' in sec[:200]:
        return s
    sec = sec.replace('<section class="slide" id="s%d"' % n, '<section class="slide" id="s%d" data-steps="4"' % n, 1)

    def src(name):
        return re.search(r'data-name="%s"[^>]*src="(assets/[^"]+)"' % name, sec).group(1)

    outline, filled = src('Picture 5'), src('Picture 8')      # 윤곽 원 / 원래 채워져 있던 원
    sec = re.sub(r'(data-name="Picture 8"[^>]*src=")assets/[^"]+', lambda m: m.group(1) + outline, sec, count=1)
    fills = ''.join(
        '<img class="el pic stepfill" data-fill="%d" style="left:%spx;top:354.0px;width:%spx;height:%spx;" src="%s" alt="" draggable="false">\n'
        % (k, x, w, w, filled) for k, (x, w) in enumerate(CIRCLES, 1))
    sec = sec.replace('<div class="el txt" data-name="TextBox 9"', fills + '<div class="el txt" data-name="TextBox 9"', 1)
    for t in (13, 14):    # 채워져 있던 원의 검은 글자 -> 흰색 (채워질 때만 검정)
        sec = re.sub(r'(data-name="TextBox %d".*?)color:rgba\(0,0,0,0\.92\)' % t,
                     lambda m: m.group(1) + 'color:rgba(255,255,255,0.92)', sec, count=1, flags=re.S)
    for t in range(9, 17):
        sec = sec.replace('data-name="TextBox %d"' % t, 'data-name="TextBox %d" data-stext="%d"' % (t, (t - 7) // 2), 1)
    return s[:i] + sec + s[j:]


def patch(s):
    for n in STEP_SLIDES:
        s = patch_slide(s, n)
    if 'function applyStep' in s:
        return s
    s = s.replace('#strip{position:fixed', CSS + '#strip{position:fixed', 1)
    s = s.replace('function go(n){', 'function _go(n){', 1)
    s = s.replace('function toggleFS(){', JS + 'function toggleFS(){', 1)
    s = s.replace("e.preventDefault();go(cur+1)", "e.preventDefault();next()")
    s = s.replace("e.preventDefault();go(cur-1)", "e.preventDefault();prev()")
    s = s.replace("getElementById('prev').onclick=()=>go(cur-1)", "getElementById('prev').onclick=prev")
    s = s.replace("getElementById('next').onclick=()=>go(cur+1)", "getElementById('next').onclick=next")
    return s


if __name__ == '__main__':
    p = sys.argv[1]
    t = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(patch(t))
    print('ok')
