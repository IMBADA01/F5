#!/usr/bin/env python3
"""임시 일러스트 생성기 (실제 사진이 생기면 src/assets/ 의 같은 이름 webp 만 교체하면 된다).
   python3 tools/make_images.py  →  src/assets/*.svg, *.webp"""
import random, pathlib, sys
from playwright.sync_api import sync_playwright
from PIL import Image

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "src" / "assets"
FONT = 'font-family="Noto Sans CJK KR, Noto Sans KR, Malgun Gothic, sans-serif"'

# ───────────────── 편의점 ─────────────────
def bag(x,y,w,h,c1,c2,title,sub,tilt=0):
    z=8; n=int(w/z)
    top="".join(f"L{x+i*z+z/2},{y+(6 if i%2==0 else 0)} " for i in range(n+1))
    bot="".join(f"L{x+w-i*z-z/2},{y+h-(6 if i%2==0 else 0)} " for i in range(n+1))
    path=f"M{x},{y+3} {top} L{x+w},{y+h-3} {bot} Z"; cx=x+w/2
    return f'''<g transform="rotate({tilt} {cx} {y+h})"><path d="{path}" fill="url(#g{c1[1:]})" stroke="rgba(0,0,0,.35)" stroke-width="1.5"/>
<rect x="{x+4}" y="{y+16}" width="9" height="{h-32}" fill="rgba(255,255,255,.12)"/>
<ellipse cx="{cx}" cy="{y+h*0.5}" rx="{w*0.36}" ry="{h*0.2}" fill="rgba(255,255,255,.92)"/>
<text x="{cx}" y="{y+h*0.5-2}" text-anchor="middle" font-size="{w*0.15:.0f}" font-weight="800" fill="{c2}">{title}</text>
<text x="{cx}" y="{y+h*0.5+w*0.13:.0f}" text-anchor="middle" font-size="{w*0.085:.0f}" font-weight="600" fill="#333">{sub}</text>
<circle cx="{x+w*0.2}" cy="{y+h*0.2}" r="{w*0.08}" fill="rgba(255,255,255,.35)"/><circle cx="{x+w*0.78}" cy="{y+h*0.82}" r="{w*0.06}" fill="rgba(255,255,255,.25)"/></g>'''

def badge(cx,cy,r=44):
    return f'''<g><circle cx="{cx}" cy="{cy}" r="{r+6}" fill="rgba(255,60,60,.25)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#e8322f" stroke="#fff" stroke-width="3"/>
<text x="{cx}" y="{cy+11}" text-anchor="middle" font-size="34" font-weight="900" fill="#fff">1+1</text></g>'''

def tag(x,y,txt,w=170):
    return f'''<g><rect x="{x}" y="{y}" width="{w}" height="46" rx="4" fill="#f4f1e6"/><rect x="{x}" y="{y}" width="{w}" height="9" rx="2" fill="#e8322f"/>
<text x="{x+w/2}" y="{y+37}" text-anchor="middle" font-size="25" font-weight="800" fill="#222">{txt}</text></g>'''

DEFS='''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1424"/><stop offset="1" stop-color="#14263f"/></linearGradient>
<linearGradient id="gF39b44" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6a13a"/><stop offset="1" stop-color="#d9631f"/></linearGradient>
<linearGradient id="g4a90d9" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5aa8ee"/><stop offset="1" stop-color="#2a5fb8"/></linearGradient>
<linearGradient id="gd95f9e" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ee7fb0"/><stop offset="1" stop-color="#b8386f"/></linearGradient>
<linearGradient id="shelf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8d97a6"/><stop offset="1" stop-color="#4b5565"/></linearGradient>
<linearGradient id="light" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe6ff" stop-opacity=".9"/><stop offset="1" stop-color="#cfe6ff" stop-opacity="0"/></linearGradient>
<filter id="blur"><feGaussianBlur stdDeviation="14"/></filter></defs>'''

def store_shelf(variant):
    W,H=1200,560; random.seed(7)
    p=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {FONT}>',DEFS,f'<rect width="{W}" height="{H}" fill="url(#bg)"/>']
    for x in range(0,W,200): p.append(f'<rect x="{x}" y="0" width="2" height="{H}" fill="rgba(255,255,255,.035)"/>')
    p.append('<rect x="120" y="-10" width="960" height="34" rx="6" fill="#e9f3ff" opacity=".95"/>')
    p.append('<rect x="60" y="14" width="1080" height="330" fill="url(#light)" opacity=".28" filter="url(#blur)"/>')
    p.append('<rect x="0" y="150" width="1200" height="10" fill="rgba(255,255,255,.07)"/>')
    for i in range(26):
        c=random.choice(["#2d4a6e","#3a3f66","#2a5a63","#5a3a55","#52462c"]); p.append(f'<rect x="{30+i*46}" y="80" width="34" height="70" rx="5" fill="{c}" opacity=".55"/>')
    p.append('<rect x="70" y="402" width="1060" height="20" rx="3" fill="url(#shelf)"/><rect x="70" y="422" width="1060" height="90" fill="#1b2638"/><rect x="70" y="422" width="1060" height="6" fill="rgba(0,0,0,.45)"/><rect x="70" y="512" width="1060" height="6" fill="#0d1624"/>')
    left = variant in("both","original"); right = variant in("both","other")
    if left:
        p.append(tag(250,440,"1,700원"))
        for x,y,tl in [(160,225,-6),(262,200,0),(364,228,6)]: p.append(bag(x,y,110,177,"#F39b44","#c0501a","오리지널","감자칩",tl))
    if right:
        p.append(tag(780,440,"2,100원"))
        for x,y,tl,c1,c2,t,s in [(690,228,-6,"#4a90d9","#1f4f9a","바삭","크래커"),(792,200,0,"#d95f9e","#a3265f","딸기","쿠키"),(894,226,6,"#4a90d9","#1f4f9a","바삭","크래커")]: p.append(bag(x,y,110,177,c1,c2,t,s,tl))
    if variant=="both":
        p.append(badge(300,150)); p.append(badge(830,148))
        p.append('<rect x="440" y="96" width="320" height="64" rx="8" fill="#e8322f" stroke="#fff" stroke-width="3"/><text x="600" y="142" text-anchor="middle" font-size="40" font-weight="900" fill="#fff">1+1 행사중</text>')
    p.append('<rect x="70" y="402" width="1060" height="3" fill="rgba(255,255,255,.5)"/></svg>')
    return "\n".join(p),W,H

def store_empty():
    """사람 없는 편의점: 와이드(2:1)"""
    W,H=1600,800; random.seed(11)
    p=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {FONT}>',DEFS,
       '<defs><linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2a40"/><stop offset="1" stop-color="#0c1524"/></linearGradient></defs>',
       f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect y="520" width="{W}" height="280" fill="url(#floor)"/>']
    for x in range(0,W,160): p.append(f'<path d="M{x},520 L{x*1.15-120},800" stroke="rgba(255,255,255,.05)" stroke-width="2"/>')
    for x in (100,500,900,1300): p.append(f'<rect x="{x}" y="-6" width="300" height="26" rx="5" fill="#e9f3ff" opacity=".95"/><rect x="{x-30}" y="12" width="360" height="360" fill="url(#light)" opacity=".2" filter="url(#blur)"/>')
    # 진열장 3개
    def unit(x,w):
        s=f'<rect x="{x}" y="170" width="{w}" height="350" rx="6" fill="#16233a" stroke="rgba(255,255,255,.08)"/>'
        for r in range(4):
            y=205+r*80; s+=f'<rect x="{x+10}" y="{y+52}" width="{w-20}" height="7" fill="url(#shelf)"/>'
            xx=x+16
            while xx<x+w-50:
                bw=random.choice([34,40,46]); bh=random.choice([36,44,50]); c=random.choice(["#2d4a6e","#5a3a55","#2a5a63","#6b5a2c","#3a3f66","#7a3b3b"])
                s+=f'<rect x="{xx}" y="{y+52-bh}" width="{bw}" height="{bh}" rx="4" fill="{c}" opacity=".85"/>'; xx+=bw+6
        return s
    p.append(unit(60,400)); p.append(unit(520,400)); p.append(unit(980,260))
    # 계산대(오른쪽)
    p.append('<rect x="1290" y="380" width="270" height="150" rx="6" fill="#223552"/><rect x="1290" y="372" width="270" height="12" fill="url(#shelf)"/>')
    p.append('<rect x="1340" y="300" width="120" height="72" rx="6" fill="#0d1624" stroke="#5a7697"/><rect x="1352" y="312" width="96" height="40" fill="#2b4a73"/>')
    p.append(f'<text x="1400" y="340" text-anchor="middle" font-size="20" font-weight="700" fill="#9ecbff">00:00</text>')
    # 냉장고(왼쪽 끝) 가장자리 빛
    p.append(f'<rect width="{W}" height="{H}" fill="rgba(5,10,20,.18)"/></svg>')
    return "\n".join(p),W,H

# ───────────────── 이어폰 (투명 배경) ─────────────────
def earbud():
    W=H=260
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs><linearGradient id="w" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cfd6e2"/></linearGradient>
<filter id="sh"><feDropShadow dx="0" dy="8" stdDeviation="7" flood-color="#000" flood-opacity=".45"/></filter></defs>
<g transform="rotate(24 130 130)" filter="url(#sh)">
 <rect x="112" y="118" width="34" height="112" rx="17" fill="url(#w)"/>
 <ellipse cx="129" cy="98" rx="50" ry="46" fill="url(#w)"/>
 <ellipse cx="116" cy="88" rx="18" ry="12" fill="#fff" opacity=".7"/>
 <circle cx="143" cy="110" r="7" fill="#9aa5b8"/>
 <rect x="124" y="216" width="10" height="6" rx="3" fill="#9aa5b8"/>
</g></svg>''',W,H

# ───────────────── 강의 / 교재 ─────────────────
def lecture():
    W,H=1200,560
    p=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {FONT}>',DEFS,
       '<defs><linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101c30"/><stop offset="1" stop-color="#18283f"/></linearGradient></defs>',
       f'<rect width="{W}" height="{H}" fill="url(#wall)"/>']
    p.append('<rect x="250" y="70" width="700" height="260" rx="8" fill="#17332f" stroke="#7a5a3a" stroke-width="10"/>')
    p.append('<text x="600" y="190" text-anchor="middle" font-size="56" font-weight="700" fill="#e9f5ee" opacity=".92">테세우스의 배의 역설</text>')
    p.append('<path d="M390 250 q60 -26 120 0 t120 0 t120 0" stroke="#e9f5ee" stroke-width="4" fill="none" opacity=".55"/>')
    p.append('<rect x="250" y="326" width="700" height="12" fill="#7a5a3a"/><rect x="320" y="338" width="90" height="10" fill="#e9f5ee" opacity=".7"/>')
    # 교수님 실루엣
    p.append('<g fill="#0a1220"><ellipse cx="1010" cy="214" rx="38" ry="44"/><path d="M950 520 q0 -230 60 -230 t60 230 z"/><rect x="930" y="330" width="100" height="10" rx="5" transform="rotate(-18 930 330)"/></g>')
    p.append('<rect x="975" y="190" width="70" height="8" rx="4" fill="#5a7697" opacity=".7"/>')
    # 책상 줄
    for row,(y,s,op) in enumerate([(430,1.0,.9),(488,1.25,1)]):
        for i in range(5):
            x=60+i*230+row*70; w=170*s
            p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{18*s}" rx="4" fill="#223552" opacity="{op}"/><rect x="{x+10}" y="{y+18*s}" width="{w-20}" height="{40*s}" fill="#0f1a2c" opacity="{op}"/>')
    p.append('<rect width="1200" height="560" fill="rgba(5,10,20,.16)"/></svg>')
    return "\n".join(p),W,H

def textbook():
    W,H=800,480
    p=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {FONT}>',
       '<defs><linearGradient id="pg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e9e2d0"/><stop offset=".5" stop-color="#f7f2e4"/><stop offset="1" stop-color="#e9e2d0"/></linearGradient>',
       '<filter id="sh"><feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#000" flood-opacity=".55"/></filter></defs>',
       '<rect width="800" height="480" fill="#0e1828"/><rect y="380" width="800" height="100" fill="#1a2a44"/>']
    p.append('<g filter="url(#sh)"><path d="M60 80 L400 100 L400 400 L60 380 Z" fill="url(#pg)" stroke="#b9ad90"/><path d="M740 80 L400 100 L400 400 L740 380 Z" fill="url(#pg)" stroke="#b9ad90"/><rect x="396" y="98" width="8" height="304" fill="#bdb294"/></g>')
    for i in range(9): p.append(f'<rect x="{92}" y="{124+i*28}" width="{(250 if i%3 else 190)}" height="7" rx="3" fill="#8b826d" opacity=".55" transform="skewY(2.6)"/>')
    p.append('<text x="92" y="116" font-size="26" font-weight="800" fill="#3b3426" transform="skewY(2.6)">테세우스의 배</text>')
    # 오른쪽 쪽: 배 삽화
    p.append('<g transform="translate(560 235)"><path d="M-130 40 q130 90 260 0 l-24 -34 h-212 z" fill="#8a5a33" stroke="#4a2f1a" stroke-width="4"/><rect x="-4" y="-120" width="8" height="130" fill="#4a2f1a"/>')
    p.append('<path d="M6 -112 q90 40 90 108 h-90 z" fill="#f3efe2" stroke="#8b826d" stroke-width="3"/><path d="M-6 -100 q-70 36 -70 96 h70 z" fill="#e6e0cf" stroke="#8b826d" stroke-width="3"/>')
    p.append('<path d="M-170 60 q40 -14 80 0 t80 0 t80 0 t80 0 t80 0" stroke="#5b86b8" stroke-width="5" fill="none" opacity=".8"/></g>')
    p.append('</svg>')
    return "\n".join(p),W,H

def render(name, svg, w, h, alpha=False, lossless=False):
    (ASSETS/f"{name}.svg").write_text(svg,encoding="utf-8")
    with sync_playwright() as pw:
        b=pw.chromium.launch(); pg=b.new_page(viewport={"width":w,"height":h})
        pg.goto((ASSETS/f"{name}.svg").as_uri()); pg.screenshot(path=str(ASSETS/f"{name}.png"),omit_background=alpha); b.close()
    im=Image.open(ASSETS/f"{name}.png"); im=im.convert("RGBA" if alpha else "RGB")
    im.save(ASSETS/f"{name}.webp",**({"lossless":True,"method":6} if (alpha or lossless) else {"quality":90,"method":6}))
    (ASSETS/f"{name}.png").unlink()
    print("  ",name,im.size,(ASSETS/f"{name}.webp").stat().st_size//1024,"KB")

if __name__=="__main__":
    # 편의점·테세우스 교재/이론 이미지는 제공받은 원본 사진으로 교체했으므로 생성하지 않는다.
    s,w,h=earbud(); render("earbud",s,w,h,alpha=True)
    s,w,h=lecture(); render("lecture-hall",s,w,h)
