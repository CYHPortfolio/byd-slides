"""index.html에 '단계별 등장' 기능을 덧붙인다 (여러 번 실행해도 한 번만 적용).
사용: python add_steps.py index.html
 - 3번 슬라이드: 빈 원 → 다음(→) 누를 때마다 선정 이유 → 목적 → 목표 → 대상 모델 순서로 원이 채워지고 이전 원은 비워짐
"""
import re, sys

def patch(s):
    if 'data-steps=' in s:
        return s
    # --- 3번 슬라이드 마크업 ---
    i = s.index('<section class="slide" id="s3"'); j = s.index('</section>', i)
    sec = s[i:j]
    sec = sec.replace('<section class="slide" id="s3"', '<section class="slide" id="s3" data-steps="4"', 1)
    # 가운데(원래 채워져 있던) 원 → 윤곽 원으로 교체
    sec = sec.replace('data-name="Picture 8" style="left:710.0px;top:354.0px;width:278.0px;height:278.0px;" src="assets/image32.png"',
                      'data-name="Picture 8" style="left:710.0px;top:354.0px;width:278.0px;height:278.0px;" src="assets/image26.png"')
    # 채움 레이어 4개 (글자 위가 아니라 글자 밑)
    fills = ''.join(
        f'<img class="el pic stepfill" data-fill="{k}" style="left:{x}px;top:354.0px;width:{w}px;height:{w}px;" src="assets/image32.png" alt="" draggable="false">\n'
        for k, (x, w) in enumerate([(195, 279), (453, 279), (710, 278), (966, 279)], 1))
    sec = sec.replace('<div class="el txt" data-name="TextBox 9"', fills + '<div class="el txt" data-name="TextBox 9"', 1)
    # 가운데 원 글자: 검정 → 흰색(채워질 때만 검정)
    for n in (13, 14):
        sec = re.sub(r'(data-name="TextBox %d".*?)color:rgba\(0,0,0,0\.92\)' % n, r'\1color:rgba(255,255,255,0.92)', sec, count=1, flags=re.S)
    # 글자 상자에 단계 번호 표시
    for n in range(9, 17):
        sec = sec.replace('data-name="TextBox %d"' % n, 'data-name="TextBox %d" data-stext="%d"' % (n, (n - 7) // 2), 1)
    s = s[:i] + sec + s[j:]
    # --- CSS ---
    css = (".stepfill{opacity:0;transition:opacity .5s ease}.stepfill.on{opacity:1}\n"
           "[data-stext] span{transition:color .5s ease}[data-stext].on span{color:rgba(0,0,0,.92)!important}\n")
    s = s.replace('#strip{position:fixed', css + '#strip{position:fixed', 1)
    # --- JS: go() 감싸기 + next/prev ---
    s = s.replace('function go(n){', 'function _go(n){', 1)
    js = """let step=0;
const stepsOf=i=>+all[i].dataset.steps||0;
function applyStep(){const e=all[cur];e.querySelectorAll('[data-fill]').forEach(x=>x.classList.toggle('on',+x.dataset.fill===step));e.querySelectorAll('[data-stext]').forEach(x=>x.classList.toggle('on',+x.dataset.stext===step))}
function go(n,back){_go(n);step=back?stepsOf(cur):0;applyStep()}
function next(){if(step<stepsOf(cur)){step++;applyStep()}else go(cur+1)}
function prev(){if(step>0){step--;applyStep()}else go(cur-1,true)}
"""
    s = s.replace('function toggleFS(){', js + 'function toggleFS(){', 1)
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
