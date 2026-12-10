"""파워포인트처럼 번호를 입력하고 Enter 를 누르면 그 슬라이드로 이동하는 기능을 넣는다.
사용: python goto_page.py index.html   (여러 번 실행해도 한 번만 적용)
 - 입력 중인 번호는 화면 아래에 잠깐 표시, 3초 동안 입력이 없거나 Esc 를 누르면 취소
 - 전체 장수보다 큰 번호는 마지막 장으로 이동
"""
import sys

JS = """/* 번호 + Enter 로 슬라이드 이동 */
(function(){
  var buf='',timer,box=document.createElement('div');
  box.id='goto';box.style.cssText="position:fixed;left:50%;bottom:calc(var(--strip,0px) + 24px);transform:translateX(-50%);z-index:50;display:none;padding:8px 22px;border-radius:10px;background:rgba(0,0,0,.75);color:#fff;font:600 24px Pretendard,'Malgun Gothic',sans-serif;pointer-events:none";
  document.body.appendChild(box);
  function show(){box.textContent=buf+' / '+N+'  ↵';box.style.display=buf?'block':'none'}
  function clear(){buf='';clearTimeout(timer);show()}
  document.addEventListener('keydown',function(e){
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    if(/^[0-9]$/.test(e.key)){e.preventDefault();buf=(buf+e.key).slice(-3);clearTimeout(timer);timer=setTimeout(clear,3000);show()}
    else if(e.key==='Enter'&&buf){e.preventDefault();var n=+buf;clear();if(n>0)go(n-1)}
    else if(buf){if(e.key==='Backspace'){e.preventDefault();buf=buf.slice(0,-1);show()}else clear()}
  });
})();
"""
ANCHOR = "addEventListener('resize',fit);fit();"


def patch(s):
    if "box.id='goto'" in s:
        return s
    assert s.count(ANCHOR) == 1
    return s.replace(ANCHOR, JS + ANCHOR)


if __name__ == '__main__':
    p = sys.argv[1]
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = patch(raw.replace('\r\n', '\n'))
    open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))
    print('ok')
