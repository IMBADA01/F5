#!/usr/bin/env python3
"""F5 빌드 스크립트.
src/story.twee + src/story.css + src/story.js + src/assets/*  →  F5-Twine.html (+ index.html)

F5-Twine.html 은 두 가지 용도를 겸한다.
  1) 브라우저에서 그대로 실행 (SugarCube 2.37.3 런타임 포함)
  2) Twine 2 → 라이브러리 → 가져오기 로 불러와 유닛을 직접 편집
Twine에서 수정한 뒤에는 "파일로 게시"로 내보내고, 그 HTML을 이 저장소의 F5-Twine.html 자리에 덮어쓰면 된다.

사용법:  python3 build.py
"""
import re, json, base64, html, pathlib, sys

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"

STORY_NAME = "흔적의 도시 - F5 같은 파일이 있습니다"
PAGE_TITLE = "흔적의 도시 | F5 : 같은 파일이 있습니다."
SEO_META = (
    '<meta name="google-site-verification" content="-qT5l6W0xN_R02nQaI0HOToC5u9mhPkcUGKgkSoG39Y" />\n'
    '<meta name="naver-site-verification" content="3781d578bbe781e2de46ef1df2241635c00bafd3" />\n'
    '<meta name="description" content="하이퍼서사 《흔적의 도시》 속 인터랙티브 작품 〈F5 : 같은 파일이 있습니다.〉 — 같은 얼굴, 같은 기억을 가진 두 이현. 79개 유닛을 클릭으로 오가는 Twine 하이퍼서사.">\n'
    '<link rel="canonical" href="https://imbada01.github.io/F5/">\n'
    '<meta property="og:type" content="website">\n'
    '<meta property="og:title" content="F5 : 같은 파일이 있습니다. | 흔적의 도시 하이퍼서사">\n'
    '<meta property="og:description" content="새로고침해도 사라지지 않는 오류. 같은 얼굴, 같은 기억을 가진 두 이현의 하이퍼서사.">\n'
    '<meta property="og:url" content="https://imbada01.github.io/F5/">\n'
    '<meta property="og:image" content="https://imbada01.github.io/F5/blog/banner.png">\n'
    '<meta name="twitter:card" content="summary_large_image">')
IFID = "006F1EC0-6E25-4503-9939-198E6FAC95C3"      # 기존 작품과 동일 IFID 유지
START = "F5 : 같은 파일이 있습니다."
TAG_COLORS = {"원본": "green", "원본수정": "blue", "노션추가": "purple",
              "재구성": "yellow", "미완성": "red", "보존분기": "",
              "대본반영": "purple", "임바다분기": "orange", "분기끝": "red", "임시연결": "yellow", "bg-dusk": "", "경민현준": "blue"}

IMAGES = {                                   # {{IMG:이름}} → data URI
    "phone":  ("assets/phone.webp",  "image/webp"),
    "intro_phone": ("assets/intro-phone.webp", "image/webp"),
    "park":      ("assets/park.webp",      "image/webp"),   # True Color? 밤 공원
    "faucet":    ("assets/faucet.webp",    "image/webp"),   # 또각65iQ6rCBCg== 수도꼭지
    "moth_face": ("assets/moth_face.webp", "image/webp"),   # 또각65iQ6rCBCg== 나방 얼굴   # 계속되는 알람음 움짤 (알림이 뜨는 갤럭시)
    "call_2cost":    ("assets/call_2cost.webp",    "image/webp"),   # 장?난 걸려 오는 전화
    "call_blocked":  ("assets/call_blocked.webp",  "image/webp"),   # Suc/cess? 발신자 표시 제한
    "trauma_bunny":  ("assets/trauma_bunny.webp",  "image/webp"),   # trauma 예시
    "street_walk":   ("assets/street_walk.webp",   "image/webp"),   # 귀가
    "street_gaze":   ("assets/street_gaze.webp",   "image/webp"),   # 시선
    "street_eyes":   ("assets/street_eyes.webp",   "image/webp"),   # 7Iuc7ISg (시선 변형, 붉은 눈 합성)
    "theseus_answer":("assets/theseus_answer.webp","image/webp"),   # story 과제의 답
    "two_selves":    ("assets/two_selves.webp",    "image/webp"),   # story 마지막
    "mirror": ("assets/mirror.webp", "image/webp"),
    "banner": ("assets/banner-recovered.webp", "image/webp"),
    "earbud":  ("assets/earbud.webp", "image/webp"),
    "lecture": ("assets/lecture-hall.webp", "image/webp"),
    "textbook": ("assets/theseus-ship-book.jpg", "image/jpeg"),   # 강의: 교재(제공받은 원본)
    "theory":   ("assets/theseus-theory.png", "image/png"),       # 테세우스의 배: 이론(제공받은 원본)
    "cc":     ("assets/cc-by-nc-nd.jpg", "image/jpeg"),
}

IMAGES["eyes_cafe"] = ("assets/eyes_cafe.webp", "image/webp")            # 7Iuc7ISg: 유리창마다 눈이 박힌 길거리
IMAGES["moth_lamp"] = ("assets/moth_lamp.webp", "image/webp")        # 귀가: 전봇대에 나방
IMAGES["normal_face"] = ("assets/normal_face.webp", "image/webp")        # 또각: 정상으로 돌아온 이현 얼굴
for _f in sorted((SRC / "assets").glob("gm*.webp")):      # 경민·현준 대본 이미지
    IMAGES[_f.stem] = ("assets/" + _f.name, "image/webp")

def data_uri(key):
    path, mime = IMAGES[key]
    b = (SRC / path).read_bytes()
    return f"data:{mime};base64," + base64.b64encode(b).decode()

def esc(s):                                   # Twine 게시 형식과 동일한 이스케이프
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;").replace("'", "&#39;"))

def parse_twee(text):
    text = re.sub(r"\A\s*/\*.*?\*/", "", text, count=1, flags=re.S)
    parts = re.split(r"^:: ", text, flags=re.M)[1:]
    out = []
    for p in parts:
        head, _, body = p.partition("\n")
        m = re.match(r"(.*?)\s*(?:\[([^\]]*)\])?\s*(\{.*\})?\s*$", head)
        name, tags, meta = m.group(1), (m.group(2) or ""), json.loads(m.group(3) or "{}")
        body = re.sub(r"\{\{IMG:(\w+)\}\}", lambda k: data_uri(k.group(1)), body.strip("\n"))
        out.append((name, tags, meta.get("position", "100,100"), meta.get("size", "100,100"), body))
    return out

def build():
    passages = parse_twee((SRC / "story.twee").read_text(encoding="utf-8"))
    names = [p[0] for p in passages]
    assert len(names) == len(set(names)), "중복된 유닛 이름"
    startnode = names.index(START) + 1
    # 링크 대상 검증
    for name, _, _, _, body in passages:
        for t in re.findall(r"\[\[(?:[^\]]*?->)?([^\]|]+?)\]\]", re.sub(r"data:[^\"']+", "", body)):
            if t not in names:
                sys.exit(f"깨진 링크: {name} → {t}")

    css = (SRC / "story.css").read_text(encoding="utf-8")
    # GS25 편의점 사진은 여러 유닛에서 쓰므로 CSS 변수로 한 번만 포함한다(--f5-store).
    store = base64.b64encode((SRC / "assets/convenience-store-gs25.webp").read_bytes()).decode()
    css += '\n:root{--f5-store:url("data:image/webp;base64,' + store + '")}\n'
    js = (SRC / "story.js").read_text(encoding="utf-8")
    # src/assets/sfx/receive.*, send.*, vibrate.* 가 있으면 합성음 대신 그 파일을 쓴다
    mimes = {".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".wav": "audio/wav", ".m4a": "audio/mp4"}
    sfx = {}
    for key in ("receive", "send", "vibrate"):
        for f in sorted((SRC / "assets" / "sfx").glob(key + ".*")):
            if f.suffix.lower() in mimes:
                sfx[key] = "data:%s;base64,%s" % (mimes[f.suffix.lower()], base64.b64encode(f.read_bytes()).decode())
                break
    if sfx:
        js = "setup.sfxFiles = " + json.dumps(sfx) + ";\n" + js
        print("효과음 파일 사용:", ", ".join(sfx))
    used = sorted({t for p in passages for t in p[1].split()})
    tw = []
    tw.append(f'<tw-storydata name="{esc(STORY_NAME)}" startnode="{startnode}" creator="Twine" '
              f'creator-version="2.12.1" ifid="{IFID}" zoom="0.6" format="SugarCube" '
              f'format-version="2.37.3" options="" tags="" hidden>')
    tw.append(f'<style role="stylesheet" id="twine-user-stylesheet" type="text/twine-css">{css}</style>')
    tw.append(f'<script role="script" id="twine-user-script" type="text/twine-javascript">{js}</script>')
    for t in used:
        c = TAG_COLORS.get(t, "")
        tw.append(f'<tw-tag name="{esc(t)}"' + (f' color="{c}"' if c else "") + '></tw-tag>')
    for i, (name, tags, pos, size, body) in enumerate(passages, 1):
        tw.append(f'<tw-passagedata pid="{i}" name="{esc(name)}" tags="{esc(tags)}" '
                  f'position="{pos}" size="{size}">{esc(body)}</tw-passagedata>')
    tw.append("</tw-storydata>")
    storydata = "".join(tw)

    fmt = (ROOT / "vendor/sugarcube-2.37.3-source.html").read_text(encoding="utf-8")
    page = fmt.replace("{{STORY_NAME}}", esc(PAGE_TITLE)).replace("{{STORY_DATA}}", storydata)
    ver = (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").exists() else "dev"
    page = page.replace("<head>", '<head>\n<meta name="f5-version" content="%s">' % ver, 1)
    page = page.replace("<head>", '<head>\n' + SEO_META, 1)
    (ROOT / "F5-Twine.html").write_text(page, encoding="utf-8")
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"OK  F5-Twine.html / index.html  {len(page)/1e6:.2f} MB  유닛 {len(passages)}개")

if __name__ == "__main__":
    build()
