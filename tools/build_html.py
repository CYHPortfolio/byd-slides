"""BYD.pptx -> HTML 슬라이드 변환기.  사용: python build_html.py <pptx> <출력폴더>"""
import sys, os, re, math, shutil, zipfile, html
from lxml import etree

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'rel': 'http://schemas.openxmlformats.org/package/2006/relationships'}
A = '{%s}' % NS['a']; R = '{%s}' % NS['r']
E2P = 12700.0                      # EMU -> px (슬라이드 1440px 기준)
LH_BASE = 1.2                      # PPT 줄간격 100% 기준 배율 (비교 후 조정)

FONTS = {  # PPT 글꼴명 -> (CSS family, weight): 모든 글꼴을 Pretendard로 통일, 굵기만 원본에 맞춤
    'Pretendard Light': ("Pretendard", 300),
    'Noto Sans CJK KR Light': ("Pretendard", 300),
    'Noto Sans CJK KR Medium': ("Pretendard", 500),
    'Noto Sans CJK KR Thin': ("Pretendard", 200),
    'Oswald Light': ("Pretendard", 300),
    'Oswald Regular': ("Pretendard", 400),
}

def px(v): return round(int(v) / E2P, 2)

def color(el):
    """solidFill 요소 -> css rgba (없으면 None)"""
    if el is None: return None
    sf = el.find('a:solidFill', NS)
    if sf is None: return None
    c = sf.find('a:srgbClr', NS)
    if c is None: return None
    h = c.get('val'); al = c.find('a:alpha', NS)
    a = int(al.get('val')) / 100000 if al is not None else 1
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f'rgba({r},{g},{b},{a:g})' if a < 1 else f'#{h.lower()}'

def shadow(sppr):
    s = sppr.find('a:effectLst/a:outerShdw', NS) if sppr is not None else None
    if s is None: return ''
    d = int(s.get('dist', 0)) / E2P; ang = math.radians(int(s.get('dir', 0)) / 60000)
    bl = int(s.get('blurRad', 0)) / E2P
    return f'text-shadow:{d*math.cos(ang):.2f}px {d*math.sin(ang):.2f}px {bl:.2f}px {color(s) or "#000"};'

def paras(txbody, base_fs=None):
    out = []
    for p in txbody.findall('a:p', NS):
        ppr = p.find('a:pPr', NS)
        algn = {'l': 'left', 'ctr': 'center', 'r': 'right', 'just': 'justify'}.get(ppr.get('algn') if ppr is not None else 'l', 'left')
        ls = p.find('a:pPr/a:lnSpc/a:spcPct', NS)
        lh = (int(ls.get('val')) / 100000) * LH_BASE if ls is not None else LH_BASE
        runs = []
        for r in p.findall('a:r', NS):
            rp = r.find('a:rPr', NS)
            fam, w = FONTS.get((rp.find('a:latin', NS).get('typeface') if rp.find('a:latin', NS) is not None else ''), ("Pretendard", 300))
            if rp.get('b') == '1': w = 700
            st = f"font-family:{fam},'Malgun Gothic',sans-serif;font-weight:{w};font-size:{int(rp.get('sz'))/100:g}px;"
            if rp.get('i') == '1': st += 'font-style:italic;'
            if rp.get('spc') not in (None, '0'): st += f"letter-spacing:{int(rp.get('spc'))/100:g}px;"
            c = color(rp)
            if c: st += f'color:{c};'
            runs.append(f'<span style="{st}">{html.escape(r.findtext("a:t", "", NS))}</span>')
        for br in p.findall('a:br', NS): runs.append('<br>')
        txt = ''.join(runs) or '&nbsp;'
        out.append(f'<p style="text-align:{algn};line-height:{lh:.3f}">{txt}</p>')
    return ''.join(out)

def xfrm_box(x, extra=''):
    off = x.find('a:off', NS); ext = x.find('a:ext', NS)
    st = f"left:{px(off.get('x'))}px;top:{px(off.get('y'))}px;width:{px(ext.get('cx'))}px;height:{px(ext.get('cy'))}px;"
    rot = int(x.get('rot', 0)) / 60000
    tf = ''
    if rot: tf += f'rotate({rot:g}deg) '
    if x.get('flipH') == '1': tf += 'scaleX(-1) '
    if tf: st += f'transform:{tf.strip()};'
    return st

def build(pptx, out):
    z = zipfile.ZipFile(pptx)
    os.makedirs(os.path.join(out, 'assets'), exist_ok=True)
    pres = etree.fromstring(z.read('ppt/presentation.xml'))
    prel = etree.fromstring(z.read('ppt/_rels/presentation.xml.rels'))
    rid2t = {r.get('Id'): r.get('Target') for r in prel}
    slides = [rid2t[s.get(R + 'id')] for s in pres.find('p:sldIdLst', NS)]
    used = set(); html_slides = []
    def asset(name):
        base = os.path.basename(name)
        if base not in used:
            used.add(base)
            ov = os.path.join(os.path.dirname(__file__), 'overrides', base)   # 교체본(예: 누끼 딴 자동차)이 있으면 우선 사용
            if os.path.exists(ov): shutil.copyfile(ov, os.path.join(out, 'assets', base))
            else:
                with z.open('ppt/media/' + base) as f, open(os.path.join(out, 'assets', base), 'wb') as g: shutil.copyfileobj(f, g)
        return 'assets/' + base
    for n, target in enumerate(slides, 1):
        sx = etree.fromstring(z.read('ppt/' + target))
        rels = {r.get('Id'): r.get('Target') for r in etree.fromstring(z.read(f'ppt/slides/_rels/{os.path.basename(target)}.rels'))}
        bg = color(sx.find('p:cSld/p:bg/p:bgPr', NS)) or '#000'
        parts = []
        for sh in sx.find('p:cSld/p:spTree', NS):
            tag = etree.QName(sh).localname
            if tag == 'pic':
                nm = sh.find('p:nvPicPr/p:cNvPr', NS).get('name')
                x = sh.find('p:spPr/a:xfrm', NS); box = xfrm_box(x)
                blip = sh.find('p:blipFill/a:blip', NS)
                src = asset(rels[blip.get(R + 'embed')])
                am = blip.find('a:alphaModFix', NS)
                op = f"opacity:{int(am.get('amt'))/100000:g};" if am is not None else ''
                vf = sh.find('p:nvPicPr/p:nvPr/a:videoFile', NS)
                if vf is not None:
                    # 동영상 대신 첫 장면 이미지로 표시
                    parts.append(f'<img class="el pic" data-name="{nm}" style="{box}{op}" src="{src}" alt="" draggable="false">')
                elif n == 2 and nm == 'Picture 2':
                    # 2번 슬라이드 물결: 같은 이미지를 4겹으로 쌓아 겹마다 다르게 움직이게 함 (스타일은 template.html의 .wv*)
                    for k in range(1, 5):
                        parts.append(f'<img class="el pic wv wv{k}" data-name="{nm}" style="{box}{op}" src="{src}" alt="" draggable="false">')
                else:
                    parts.append(f'<img class="el pic" data-name="{nm}" style="{box}{op}" src="{src}" alt="" draggable="false">')
            elif tag == 'sp':
                nm = sh.find('p:nvSpPr/p:cNvPr', NS).get('name')
                sppr = sh.find('p:spPr', NS); x = sppr.find('a:xfrm', NS)
                bp = sh.find('p:txBody/a:bodyPr', NS)
                pad = f"padding:{px(bp.get('tIns',0))}px {px(bp.get('rIns',0))}px {px(bp.get('bIns',0))}px {px(bp.get('lIns',0))}px;"
                jc = {'t': 'flex-start', 'ctr': 'center', 'b': 'flex-end'}.get(bp.get('anchor', 't'), 'flex-start')
                ws = '' if bp.get('wrap') != 'none' else 'white-space:nowrap;'
                fill = color(sppr)
                bgc = f'background:{fill};' if fill else ''
                parts.append(f'<div class="el txt" data-name="{nm}" style="{xfrm_box(x)}{pad}justify-content:{jc};{ws}{bgc}{shadow(sppr)}">{paras(sh.find("p:txBody", NS))}</div>')
            elif tag == 'graphicFrame':
                nm = sh.find('p:nvGraphicFramePr/p:cNvPr', NS).get('name')
                x = sh.find('p:xfrm', NS)
                tbl = sh.find('.//a:tbl', NS)
                cols = ''.join(f'<col style="width:{px(g.get("w"))}px">' for g in tbl.findall('a:tblGrid/a:gridCol', NS))
                rows = []
                for tr in tbl.findall('a:tr', NS):
                    cells = []
                    for tc in tr.findall('a:tc', NS):
                        if tc.get('hMerge') or tc.get('vMerge'): continue
                        pr = tc.find('a:tcPr', NS)
                        bd = ''
                        for side, t in (('left', 'lnL'), ('right', 'lnR'), ('top', 'lnT'), ('bottom', 'lnB')):
                            ln = pr.find('a:' + t, NS)
                            if ln is not None and ln.get('w') and color(ln):
                                bd += f"border-{side}:{px(ln.get('w'))}px solid {color(ln)};"
                        fc = color(pr)
                        bd += f'background:{fc};' if fc else ''
                        va = {'t': 'top', 'ctr': 'middle', 'b': 'bottom'}.get(pr.get('anchor', 't'), 'top')
                        cs = f' colspan="{tc.get("gridSpan")}"' if tc.get('gridSpan') else ''
                        rs = f' rowspan="{tc.get("rowSpan")}"' if tc.get('rowSpan') else ''
                        cells.append(f'<td{cs}{rs} style="padding:{px(pr.get("marT",0))}px {px(pr.get("marR",0))}px {px(pr.get("marB",0))}px {px(pr.get("marL",0))}px;vertical-align:{va};{bd}">{paras(tc.find("a:txBody", NS))}</td>')
                    rows.append(f'<tr style="height:{px(tr.get("h"))}px">{"".join(cells)}</tr>')
                parts.append(f'<table class="el tbl" data-name="{nm}" style="{xfrm_box(x)}"><colgroup>{cols}</colgroup>{"".join(rows)}</table>')
        html_slides.append(f'<section class="slide" id="s{n}" style="background:{bg}">\n' + '\n'.join(parts) + '\n</section>')
    tpl = open(os.path.join(os.path.dirname(__file__), 'template.html'), encoding='utf-8').read()
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('<!--SLIDES-->', '\n'.join(html_slides)).replace('__N__', str(len(slides))))
    print(len(slides), 'slides,', len(used), 'assets')

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
