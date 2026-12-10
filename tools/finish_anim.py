"""애니메이션 도중에 '다음'을 누르면 먼저 완성 화면을 보여주고, 한 번 더 누르면 넘어가게 한다.
사용: python finish_anim.py index.html   (여러 번 실행해도 한 번만 적용)
"""
import sys

JS = """/* 애니메이션 도중의 '다음'은 넘기지 않고 완성 화면부터 보여준다 */
function finishAnim(){
  const s=all[cur],DECOR=['fx14Glow','fx14RunIn'];  // 화면이 다 나온 뒤의 장식 효과는 기다리지 않는다
  const list=s.getAnimations({subtree:true}).filter(a=>a.effect&&isFinite(a.effect.getComputedTiming().endTime));
  if(!list.some(a=>a.playState==='running'&&a.effect.target!==s&&!DECOR.includes(a.animationName)))return false;  // 슬라이드 자체의 전환 효과도 제외
  list.forEach(a=>a.finish());
  s.dispatchEvent(new CustomEvent('deckfinish'));  // 스크립트로 그리는 효과(숫자 올리기)도 끝낸다
  return true;
}
"""

OLD_NEXT = 'function next(){if(step<stepsOf(cur))'
NEW_NEXT = 'function next(){if(finishAnim())return;if(step<stepsOf(cur))'
COUNT = "function stop(){run++;nums.forEach(function(n){n.t.textContent=n.full})}"
LISTEN = "\n  sl.addEventListener('deckfinish',stop);"


def patch(s):
    if 'function finishAnim()' in s:
        return s
    assert s.count(OLD_NEXT) == 1
    s = s.replace(OLD_NEXT, JS + NEW_NEXT)
    if COUNT in s:
        s = s.replace(COUNT, COUNT + LISTEN)
    return s


if __name__ == '__main__':
    p = sys.argv[1]
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = patch(raw.replace('\r\n', '\n'))
    open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))
    print('ok')
