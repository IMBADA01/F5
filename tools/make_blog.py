#!/usr/bin/env python3
"""블로그(blog/) + sitemap.xml + robots.txt 생성.  사용법: python3 tools/make_blog.py"""
import re, html, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://imbada01.github.io/F5/"
rows = []
for l in (ROOT/"docs/유닛_바로가기.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\| ([SMBKH]\d\d) \| (.+?) \| (.+?) \| (https\S+) \|", l)
    if m: rows.append(m.groups())
assert len(rows) == 79, len(rows)
E = html.escape
TODAY = datetime.date.today().isoformat()
CSS = """
:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;background:#0b1220;color:#eaf0fa;font:17px/1.85 'Malgun Gothic','맑은 고딕',sans-serif}
a{color:#8fb4e8}a:hover{color:#fff}
header,main,footer{max-width:820px;margin:0 auto;padding:0 20px}
header{padding-top:28px}nav a{margin-right:16px;font-size:15px}
h1{font-size:30px;margin:.8em 0 .2em}h2{font-size:22px;margin:2em 0 .4em;border-bottom:1px solid #26334f;padding-bottom:.3em}
.sub{color:#9fb0cc}img.banner{width:100%;height:auto;border-radius:8px;margin-top:14px}
.cta{display:inline-block;background:#8fb4e8;color:#0b1220;padding:10px 22px;border-radius:6px;font-weight:bold;text-decoration:none;margin:6px 10px 6px 0}
.cta:hover{background:#fff;color:#0b1220}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{border-bottom:1px solid #26334f;padding:6px 8px;text-align:left}
footer{padding:30px 20px 50px;color:#9fb0cc;font-size:14px}
ul.p{padding-left:1.2em}
"""
def page(path, title, desc, body, extra=""):
    url = BASE + path
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"CreativeWork","name":"F5 : 같은 파일이 있습니다.",'
          '"alternateName":"흔적의 도시 F5","genre":["하이퍼서사","미스터리","서스펜스"],"inLanguage":"ko",'
          '"author":[{"@type":"Person","name":"김민규"},{"@type":"Person","name":"임바다"},{"@type":"Person","name":"문현준"},{"@type":"Person","name":"김경민"}],'
          '"url":"%s","sameAs":["https://imbada01.itch.io/f5-hypernarrative"]}</script>') % BASE
    out = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}blog/banner.png"><meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="google-site-verification" content="-qT5l6W0xN_R02nQaI0HOToC5u9mhPkcUGKgkSoG39Y" />
<meta name="naver-site-verification" content="3781d578bbe781e2de46ef1df2241635c00bafd3" />
{ld}
<style>{CSS}</style></head><body>
<header><nav><a href="{BASE}blog/">블로그 홈</a><a href="{BASE}blog/units.html">유닛 목록</a><a href="{BASE}">작품 읽기</a><a href="https://imbada01.itch.io/f5-hypernarrative">itch.io</a></nav></header>
<main>{body}</main>
<footer>〈F5 : 같은 파일이 있습니다.〉 · 하이퍼서사 《흔적의 도시》 · 프로젝트 8팀 김경민 · 김민규 · 문현준 · 임바다<br>
<a rel="license" href="https://creativecommons.org/licenses/by-nc-nd/4.0/deed.ko">CC BY-NC-ND 4.0</a></footer>
</body></html>'''
    p = ROOT/path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(out, encoding="utf-8")

home = f'''<h1>F5 : 같은 파일이 있습니다.</h1>
<p class="sub">하이퍼서사 《흔적의 도시》 · 인터랙티브 미스터리 · Twine / SugarCube</p>
<img class="banner" src="banner.png" alt="F5 : 같은 파일이 있습니다. 타이틀 배너" width="1200" height="630">
<p><a class="cta" href="{BASE}">작품 읽기 (웹)</a><a class="cta" href="https://imbada01.itch.io/f5-hypernarrative">itch.io 에서 보기</a></p>
<h2>작품 소개</h2>
<p>토요일 오전 5시, 반복되는 알림음과 이해할 수 없는 메시지로 일상에 균열이 생깁니다.
〈F5 : 같은 파일이 있습니다.〉는 새로고침(F5)을 눌러 같은 하루를 다시 시작하는 구조와, 파일을 덮어쓸 때 나타나는 “같은 파일이 있습니다” 창을 겹쳐 놓은 하이퍼서사입니다.</p>
<p>나와 같은 얼굴, 같은 기억, 같은 관계를 가진 존재가 나타난다면 무엇으로 ‘진짜’를 구별할 수 있을까요? 독자는 클릭으로 이현의 시점, 도플갱어의 시점, 그리고 ‘눈을 감는다’ 라인을 오가며 직접 갈림길을 선택합니다.</p>
<h2>이렇게 읽으세요</h2>
<ul class="p"><li>PC 웹 브라우저에 최적화되어 있으며 소리가 나는 장면이 있습니다.</li>
<li>이미지나 문장, 선택지를 클릭하면 다른 유닛으로 이어지고, 순서에 상관없이 자유롭게 감상할 수 있습니다.</li>
<li>총 79개 유닛이 하이퍼링크로 연결되어 있습니다. 전체 목록은 <a href="{BASE}blog/units.html">유닛 목록</a>에서 바로 이동할 수 있습니다.</li></ul>
<h2>세 개의 라인</h2>
<ul class="p"><li><b>이현 시점 라인</b> — 일상의 이상 징후에서 도플갱어와의 대면까지.</li>
<li><b>도플갱어 시점 라인</b> — 같은 시간을 사라지고 싶지 않은 존재의 입장에서 따라갑니다.</li>
<li><b>‘눈을 감는다’ 라인</b> — 휴대폰을 집는 대신 눈을 감은 순간 갈라지는 독립된 세계선.</li></ul>
<h2>등장인물</h2>
<ul class="p"><li><b>이현</b> (24 / 남) — 털털하고 흘러가는 대로 사는 듯하나 삶에 대한 신념이 있는 인물.</li>
<li><b>도플갱어</b> (24 / 남) — 이현과 외형은 똑같으나 더 공격적이고 직설적이며 충동적인 존재.</li>
<li><b>지아</b> (24 / 여) — 남을 잘 돕지만 자신의 선택에 확신이 없어 고민하는 인물.</li></ul>
<h2>만든 사람들</h2>
<p>프로젝트 8팀. 김민규(대본·연출), 임바다(‘눈을 감는다’ 라인 집필, 연출 구현, 디자인·사이트 구현), 문현준(도플갱어 시점), 김경민(합류·결말부).</p>'''
page("blog/index.html", "F5 : 같은 파일이 있습니다. — 흔적의 도시 하이퍼서사 소개",
     "하이퍼서사 《흔적의 도시》의 인터랙티브 작품 〈F5 : 같은 파일이 있습니다.〉 소개. 같은 얼굴, 같은 기억을 가진 두 이현의 이야기와 79개 유닛 안내.", home)

tr = "\n".join(f'<tr><td>{i}</td><td><a href="{E(u)}">{E(n)}</a></td><td>{E(a)}</td></tr>' for i,(c,n,a,u) in enumerate(rows,1))
units = f'''<h1>유닛 목록</h1><p class="sub">제목을 누르면 해당 유닛부터 읽을 수 있습니다. 총 79개.</p>
<table><thead><tr><th>번호</th><th>유닛 제목</th><th>작성</th></tr></thead><tbody>{tr}</tbody></table>'''
page("blog/units.html", "F5 : 같은 파일이 있습니다. 유닛 목록 (79개) — 흔적의 도시",
     "〈F5 : 같은 파일이 있습니다.〉 79개 유닛의 제목과 바로가기 링크 전체 목록.", units)

urls = [BASE, BASE+"blog/", BASE+"blog/units.html"]
(ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
print("ok", len(rows))
