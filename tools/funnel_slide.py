"""'캠페인 흐름'(s15) 슬라이드 바로 뒤에 '캠페인 퍼널' 슬라이드를 끼워 넣는다.
사용: python funnel_slide.py index.html   (여러 번 실행해도 한 번만 적용)
 - 위쪽 버튼으로 온라인 / 오프라인 퍼널 전환 (버튼을 눌러도 슬라이드는 넘어가지 않음)
 - 막대 너비는 인원수에 비례 (150,000 = 900px)
"""
import re, sys

CX = 830            # 퍼널 중심 x
MAXW = 900          # 150,000명일 때 막대 너비
LABEL_RIGHT = 330   # 왼쪽 라벨 오른쪽 끝 x
PITCH, BAR_H = 72, 52
AREA_TOP, AREA_H = 272, 6 * PITCH      # 퍼널이 들어가는 세로 영역(가장 긴 오프라인 기준, 짧은 쪽은 가운데 정렬)
BLUE, ORANGE = '#3d84ff', '#ff9f40'

ONLINE = [('랜딩 방문', 150000), ('시승 버튼 클릭', 15000), ('폼 작성 시작', 3750), ('시승 신청 완료', 750)]
OFFLINE = [('랜딩 방문', 150000), ('팝업 버튼 클릭', 15000), ('예약 작성 시작', 9000), ('팝업 예약 완료', 4500),
           ('팝업 방문', 6500, (2700, 3800)), ('현장 시승 신청', 195)]


def fmt(n):
    return '{:,}'.format(n)


def width(n):
    return max(2.0, n / 150000 * MAXW)


def group(mode, rows):
    top0 = AREA_TOP + (AREA_H - len(rows) * PITCH) / 2
    html, polys = [], []
    for i, row in enumerate(rows):
        label, n = row[0], row[1]
        split = row[2] if len(row) > 2 else None
        w = width(n)
        y = top0 + i * PITCH
        x = CX - w / 2
        delay = 0.12 * i
        html.append('<div class="fnlabel" style="left:60px;top:%.1fpx;width:%dpx;height:%dpx;animation-delay:%.2fs">%s</div>'
                    % (y, LABEL_RIGHT - 60, BAR_H, delay, label))
        if split:
            wb = w * split[0] / n
            html.append('<div class="fnbar" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%dpx;animation-delay:%.2fs"></div>' % (x, y, wb, BAR_H, delay))
            html.append('<div class="fnbar" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%dpx;background:%s;animation-delay:%.2fs"></div>'
                        % (x + wb, y, w - wb, BAR_H, ORANGE, delay))
        else:
            html.append('<div class="fnbar" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%dpx;animation-delay:%.2fs"></div>' % (x, y, w, BAR_H, delay))
        if w >= 80:   # 막대 안에 숫자
            html.append('<div class="fnnum in" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%dpx;animation-delay:%.2fs">%s</div>'
                        % (x, y, w, BAR_H, delay + .25, fmt(n)))
        else:         # 막대 오른쪽에 숫자
            extra = ('<span class="fnsub">(예약 %s + 예약 없음 %s)</span>' % (fmt(split[0]), fmt(split[1]))) if split else ''
            html.append('<div class="fnnum out" style="left:%.1fpx;top:%.1fpx;height:%dpx;animation-delay:%.2fs">%s%s</div>'
                        % (x + w + 14, y, BAR_H, delay + .25, fmt(n), extra))
        if i + 1 < len(rows):   # 다음 단계로 좁아지는(또는 넓어지는) 연결부
            w2 = width(rows[i + 1][1])
            y1, y2 = y + BAR_H, y + PITCH
            col = 'rgba(255,159,64,.30)' if (mode == 'offline' and len(rows[i + 1]) > 2) else 'rgba(74,158,255,.24)'
            polys.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" style="animation-delay:%.2fs"/>'
                         % (CX - w / 2, y1, CX + w / 2, y1, CX + w2 / 2, y2, CX - w2 / 2, y2, col, delay + .3))
    svg = '<svg class="fnconn" style="left:0px;top:0px;width:1440px;height:810px" viewBox="0 0 1440 810">%s</svg>' % ''.join(polys)
    return '<div class="fngrp" data-mode="%s">%s%s</div>' % (mode, svg, ''.join(html))


CSS = """.fnbtn{position:absolute;top:196px;width:150px;height:48px;border-radius:24px;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:500;pointer-events:none;user-select:none;border:1.5px solid rgba(95,216,255,.45);color:rgba(255,255,255,.75);background:rgba(255,255,255,.05);transition:background .25s,color .25s,box-shadow .25s,transform .15s}
.fnbtn.on{background:linear-gradient(90deg,#3d84ff,#2fc8ff);border-color:transparent;color:#fff;box-shadow:0 0 22px rgba(61,132,255,.55)}
.fngrp{position:absolute;inset:0;opacity:0;pointer-events:none;transition:opacity .3s}
.slide[data-mode="online"] .fngrp[data-mode="online"],.slide[data-mode="offline"] .fngrp[data-mode="offline"]{opacity:1}
.fnconn{position:absolute}
.fnlabel{position:absolute;display:flex;align-items:center;justify-content:flex-end;font-size:22px;font-weight:300;color:rgba(255,255,255,.82)}
.fnbar{position:absolute;background:#3d84ff;border-radius:2px;transform-origin:center}
.fnnum{position:absolute;display:flex;align-items:center;font-size:24px;font-weight:500;color:#fff;white-space:nowrap}
.fnnum.in{justify-content:center}
.fnnum.out{color:rgba(255,255,255,.8)}
.fnsub{margin-left:14px;font-size:20px;font-weight:300;color:rgba(255,255,255,.7)}
.slide.active[data-mode="online"] .fngrp[data-mode="online"] .fnbar,.slide.active[data-mode="offline"] .fngrp[data-mode="offline"] .fnbar{animation:fnGrow .7s ease-out both}
.slide.active[data-mode="online"] .fngrp[data-mode="online"] .fnnum,.slide.active[data-mode="offline"] .fngrp[data-mode="offline"] .fnnum,
.slide.active[data-mode="online"] .fngrp[data-mode="online"] .fnlabel,.slide.active[data-mode="offline"] .fngrp[data-mode="offline"] .fnlabel,
.slide.active[data-mode="online"] .fngrp[data-mode="online"] .fnconn polygon,.slide.active[data-mode="offline"] .fngrp[data-mode="offline"] .fnconn polygon{animation:fnFade .5s ease-out both}
@keyframes fnGrow{from{transform:scaleX(0);opacity:0}to{transform:scaleX(1);opacity:1}}
@keyframes fnFade{from{opacity:0}to{opacity:1}}
"""

JS = ''  # 버튼 클릭 전환은 쓰지 않는다 (다음/이전으로만 전환, 버튼은 현재 상태 표시용)


def patch(s):
    if 'id="sF"' in s:
        return s
    i = s.index('<section class="slide" id="s15"')
    j = s.index('</section>', i) + len('</section>')
    sec15 = s[i:j]
    # 배경(Picture 2), 챕터 표시(TextBox 26, 27)는 s15에서 그대로 복사
    blocks = {}
    for m in re.finditer(r'<(?:img|div) [^\n]*(?:\n(?!<(?:img|div) |<svg|</section>)[^\n]*)*', sec15):
        blk = re.split(r'<style|<script', m.group(0))[0]
        mm = re.search(r'data-name="([^"]*)"', blk)
        if mm and mm.group(1) in ('Picture 2', 'TextBox 26', 'TextBox 27'):
            blocks[mm.group(1)] = blk.rstrip() + '\n'
    title = ('<div class="el txt flowtitle" data-name="FunnelTitle" style="left:0px;top:92px;width:1440px;height:74px;justify-content:center;">'
             '<p style="text-align:center;line-height:1.2"><span style="font-family:Pretendard,\'Malgun Gothic\',sans-serif;'
             'font-weight:300;font-size:52px;background:linear-gradient(90deg,#5aa9ff,#62dcff);-webkit-background-clip:text;'
             'background-clip:text;color:transparent;">캠페인 퍼널</span></p></div>')
    buttons = ('<div class="el fnbtn on" data-mode="online" style="left:570px">온라인</div>'
               '<div class="el fnbtn" data-mode="offline" style="left:730px">오프라인</div>')
    new = ('\n<section class="slide" id="sF" data-mode="online" style="background:#000000">\n' + blocks['Picture 2'] + title + '\n' + buttons + '\n'
           + group('online', ONLINE) + '\n' + group('offline', OFFLINE) + '\n' + blocks['TextBox 26'] + blocks['TextBox 27'] + '</section>')
    s = s[:j] + new + s[j:]
    s = s.replace('#strip{position:fixed', CSS + '#strip{position:fixed', 1)
    s = s.replace("const N=19,all=[...document.querySelectorAll('.slide')],", "const all=[...document.querySelectorAll('.slide')],N=all.length,", 1)
    s = s.replace('addEventListener(\'resize\',fit);fit();', JS + "addEventListener('resize',fit);fit();", 1)
    return s


STEP_JS = """<script>
/* 퍼널: '다음'을 누르면 온라인 → 오프라인, '이전'이면 다시 온라인 */
(function(){
  var sl=document.currentScript.closest('section');
  new MutationObserver(function(){
    var m=sl.dataset.hl==='1'?'offline':'online';
    sl.dataset.mode=m;
    sl.querySelectorAll('.fnbtn').forEach(function(b){b.classList.toggle('on',b.dataset.mode===m)});
  }).observe(sl,{attributes:true,attributeFilter:['data-hl']});
})();
</script>
"""


def add_step(s):
    i = s.index('<section class="slide" id="sF"')
    j = s.index('</section>', i)
    sec = s[i:j]
    if 'data-steps' in sec:
        return s
    sec = sec.replace('id="sF"', 'id="sF" data-steps="1"', 1) + STEP_JS
    return s[:i] + sec + s[j:]


if __name__ == '__main__':
    p = sys.argv[1]
    t = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(add_step(patch(t)))
    print('ok')
