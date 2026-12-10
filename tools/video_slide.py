"""7번과 8번 사이에 영상 슬라이드(sV)를 끼워 넣는다.
사용: python video_slide.py index.html   (여러 번 실행해도 한 번만 적용)
 - 영상: tools/overrides/story_video.mp4 (H.264로 변환본), 포스터: story_video_poster.jpg -> assets/ 로 복사
 - 누르면 재생(자동 재생 없음), 슬라이드를 나가면 정지·처음으로 (썸네일 줄에서는 포스터 이미지로 대체됨)
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDE = '''<section class="slide" id="sV" style="background:#000000">
<div class="el txt" data-name="VideoTag" style="left:52.0px;top:38.0px;width:305.0px;height:23.0px;justify-content:flex-start;"><p style="text-align:left;line-height:1.195"><span style="font-family:Pretendard,'Malgun Gothic',sans-serif;font-weight:300;font-size:12px;letter-spacing:1px;color:#ffffff;">Behind Your Drive</span></p></div>
<video class="el svid" data-name="Story Video" style="left:120px;top:67px;width:1200px;height:675px;" src="assets/story_video.mp4" poster="assets/story_video_poster.jpg" controls playsinline preload="metadata"></video>
<div class="el svbig" data-name="PlayBtn"></div>
<style>.svid{background:#000;border-radius:12px;box-shadow:0 14px 40px rgba(0,0,0,.6);outline:none}
#sV .svbig{position:absolute;left:660px;top:344px;width:120px;height:120px;border-radius:50%;background:rgba(0,0,0,.55);border:3px solid rgba(255,255,255,.85);pointer-events:none;transition:opacity .2s}
#sV .svbig:after{content:"";position:absolute;left:47px;top:34px;border-left:40px solid #fff;border-top:26px solid transparent;border-bottom:26px solid transparent}
#sV.vplaying .svbig{opacity:0}</style>
<script>
(function(){
  var sl=document.currentScript.closest('section'),v=sl.querySelector('video');
  new MutationObserver(function(){
    if(!sl.classList.contains('active')){v.pause();v.currentTime=0}
  }).observe(sl,{attributes:true,attributeFilter:['class']});
  function sync(){sl.classList.toggle('vplaying',!v.paused&&!v.ended)}
  v.addEventListener('play',sync);v.addEventListener('pause',sync);v.addEventListener('ended',sync);
  v.addEventListener('click',function(){v.blur()});
})();
</script></section>
'''

def patch(s):
    if 'id="sV"' in s:
        return s
    i = s.index('<section class="slide" id="s8"')
    return s[:i] + SLIDE + s[i:]

if __name__ == '__main__':
    p = sys.argv[1]
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = patch(raw.replace('\r\n', '\n'))
    open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))
    assets = os.path.join(os.path.dirname(os.path.abspath(p)), 'assets')
    for f in ('story_video.mp4', 'story_video_poster.jpg'):
        shutil.copy(os.path.join(HERE, 'overrides', f), os.path.join(assets, f))
    print('ok')
