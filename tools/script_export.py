#!/usr/bin/env python3
"""src/story.twee -> docs/대본/*.md (팀이 GitHub에서 대본만 읽을 수 있게 내보냄). 사용: python3 tools/script_export.py"""
import re, html, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=open(os.path.join(ROOT,'src/story.twee'),encoding='utf-8').read()
VER=open(os.path.join(ROOT,'VERSION')).read().strip()
SKIP={'PassageHeader','PassageFooter','StoryInit','StoryData','StoryTitle'}
def author(tags):
    if '임바다분기' in tags: return '임바다'
    if '문현준' in tags: return '문현준'
    if '김경민' in tags: return '김경민'
    return '김민규'
def unit(p):
    h,_,b=p.partition('\n')
    m=re.match(r':: (.*?)(?: \[([^\]]*)\])?(?: \{.*\})?\s*$',h)
    name=m.group(1).strip(); tags=(m.group(2) or '').split()
    raw=b
    b=re.sub(r'/\*.*?\*/','',b,flags=re.S)
    code=bool(re.search(r'<<run|data-seq|data-reveal|setup\.',b))
    b=re.sub(r'<<.*?>>','',b,flags=re.S)
    prev=re.search(r'f5-prev-top">\[\[(?:[^\]]*?->)?([^\]|]+?)\]\]',b); prev=prev.group(1) if prev else ''
    ch=[]
    for mm in re.finditer(r'f5-choices">(.*?)</div>',b,flags=re.S):
        ch+=re.findall(r'\[\[(.*?)->(.*?)\]\]',mm.group(1))
    nx=re.search(r'class="f5-next">\[\[다음 이야기->(.*?)\]\]',b); nx=nx.group(1) if nx else ''
    ext=re.search(r'class="f5-next"><a[^>]*href="([^"]+)"',b); ext=ext.group(1) if ext else ''
    body=re.sub(r'f5-prev-top">.*?</div>','',b,flags=re.S)
    body=re.sub(r'<div class="f5-story-next[^>]*>.*?</div>','',body,flags=re.S)
    body=re.sub(r'<span class="f5-next">.*?</span>','',body,flags=re.S)
    body=re.sub(r'<div class="f5-prev-top">.*?</div>','',body,flags=re.S)
    body=re.sub(r'\{\{IMG:(\w+)\}\}',r'\n[이미지 \1]\n',body)
    body=re.sub(r'<img [^>]*alt="([^"]*)"[^>]*>',lambda m:'\n[이미지: '+m.group(1)+']\n' if m.group(1) else '',body)
    body=re.sub(r'\[\[(?:[^\]]*?->)?([^\]|]*)\]\]',lambda m:'',body)
    body=body.replace('<br>','\n').replace('<br/>','\n')
    body=re.sub(r'</(p|button|div|li|h\d|span)>','\n',body)
    body=re.sub(r'<[^>]+>','',body); body=html.unescape(body)
    lines=[re.sub(r'[ \t]+',' ',l).strip() for l in body.split('\n')]
    lines=[l for l in lines if l]
    return dict(name=name,tags=tags,author=author(tags),prev=prev,next=nx,ext=ext,choices=ch,lines=lines,code=code)
U=[]
for p in re.split(r'(?m)^(?=:: )',S)[1:]:
    u=unit(p)
    if u['name'] in SKIP: continue
    U.append(u)
def md(u):
    o=[f"### {u['name']}",'']
    meta=[f"작성: {u['author']}"]
    if u['tags']: meta.append('태그: '+' '.join(u['tags']))
    o.append(' · '.join(meta)); o.append('')
    nxt=', '.join(f"{a} → {c}" for a,c in u['choices']) or u['next'] or ('외부 링크(새 탭)' if u['ext'] else '— (끝 또는 연출 후 자동 이동)')
    o.append(f"- 이전 이야기: {u['prev'] or '—'}"); o.append(f"- 다음/선택지: {nxt}")
    if u['ext']: o.append(f"- 외부 링크: {u['ext']}")
    if u['code']: o.append("- ※ 이 유닛의 일부 글·연출은 `src/story.js`(코드)에 있어 아래 본문에 빠졌을 수 있음")
    o.append(''); o+= ['> '+l if l.startswith('[이미지') else l for l in u['lines']]; o.append(''); o.append('---'); o.append('')
    return '\n'.join(o)
out=os.path.join(ROOT,'docs/대본'); os.makedirs(out,exist_ok=True)
head=f"# {{T}}\n\n기준 버전: v{VER} · 자동 생성(`python3 tools/script_export.py`) · 글은 `src/story.twee`에서 그대로 가져온 것이며, 코드·연출은 일부만 표시됩니다.\n\n"
allmd=head.replace('{T}','전체 대본 (유닛 %d개)'%len(U))
by={}
for u in U: by.setdefault(u['author'],[]).append(u)
allmd+='## 작성자별 유닛 수\n\n'+'\n'.join(f"- {a}: {len(v)}개" for a,v in by.items())+'\n\n'
for a in ['김민규','임바다','김경민','문현준']:
    if a in by:
        allmd+=f"## {a} 유닛\n\n"+''.join(md(u) for u in by[a])
open(os.path.join(out,'전체_대본.md'),'w',encoding='utf-8').write(allmd)
if '임바다' in by:
    open(os.path.join(out,'임바다_분기_대본.md'),'w',encoding='utf-8').write(head.replace('{T}','임바다 분기 대본 (%d개)'%len(by['임바다']))+''.join(md(u) for u in by['임바다']))
print('units',len(U),{a:len(v) for a,v in by.items()})
