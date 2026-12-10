#!/usr/bin/env python3
"""임바다 갈래(수정본 14유닛)를 src/story.twee 에 반영한다.

  claude/대본_임바다_분기_수정본.md (2026-12-10) → 유닛 HTML 생성 → story.twee 의
  「눈을 감는다」~「새로운 약속」(구 16유닛) 구간을 통째로 교체.
  본문은 수정본 대본의 문장 그대로이며, 연출은 [연출] 표기에 맞춰 setup.initBada(엔진) 조각(.bd-r)으로 붙인다.
  다시 실행해도 같은 결과(멱등)."""
import re, sys, html

ROOT = __file__.rsplit("/tools/", 1)[0]
TWEE = ROOT + "/src/story.twee"
E = html.escape


import json as _json, pathlib as _pl
_CP = _pl.Path(__file__).resolve().parent.parent/"src/unit_codes.json"
_CODES = _json.loads(_CP.read_text(encoding="utf-8")) if _CP.exists() else {}


class Unit:
    def __init__(s, name, prev, pos, tags="임바다분기 대본반영", dark=False, extra_js="", top=""):
        s.name, s.prev, s.pos, s.tags, s.dark, s.extra_js, s.top = name, prev, pos, tags, dark, extra_js, top
        s.items, s.n, s.phones = [], 0, {}

    # ── 조각 ──
    def _s(s):
        s.n += 1
        return s.n

    def _attrs(s, g, d, if_=None, extra=""):
        a = ' data-g="%d" data-s="%d"' % (g, s._s())
        if d is not None:
            a += ' data-d="%d"' % d
        if if_:
            a += ' data-if="%s"' % if_
        return a + extra

    def raw(s, h):
        s.items.append(h)

    def p(s, text, g=None, d=None, if_=None, cls="", html_=False, extra=""):
        t = text if html_ else E(text, quote=False)
        if g is None:
            a = (' data-if="%s"' % if_) if if_ else ""
            c = (' class="%s"' % cls) if cls else ""
            s.items.append("<p%s%s>%s</p>" % (c, a, t))
        else:
            s.items.append('<p class="bd-r %s"%s%s>%s</p>' % (cls, s._attrs(g, d, if_), extra, t))

    def node(s, tag, cls, inner, g, d=None, if_=None, extra=""):
        s.items.append('<%s class="bd-r %s"%s%s>%s</%s>' % (tag, cls, s._attrs(g, d, if_), extra, inner, tag))

    def sub(s, text, g, d=700, if_=None):
        s.items.append('<i class="bd-r" style="display:none"%s data-sub="%s"></i>' % (s._attrs(g, d, if_), E(text)))

    def phone(s, pid, title):
        s.phones[pid] = []
        s.items.append(("PHONE", pid, title))

    def bub(s, pid, who, text, g, d=900, if_=None, raw_=None, extra_cls="", tail=""):
        cls = "me" if who == "me" else "friend"
        sender = "나" if who == "me" else s.phones_title_name.get(pid, "지아")
        body = raw_ if raw_ is not None else E(text, quote=False)
        s.phones[pid].append(
            '<div class="f5-chat-message %s bd-r"%s><div class="f5-chat-sender">%s</div><div class="f5-chat-bubble%s">%s%s</div></div>'
            % (cls, s._attrs(g, d, if_), sender, extra_cls, body, tail))

    phones_title_name = {}

    def divider(s, pid, text):
        s.phones[pid].append('<div class="f5-chat-system">%s</div>' % E(text))

    def choice(s, g, buttons, chat=None, cls="f5-chat-options", d=300, if_=None, vanish=False, inline=False):
        b = ""
        for x in buttons:
            at = ""
            if x.get("set"):
                at += ' data-set="%s"' % x["set"]
            if x.get("say"):
                at += ' data-say="%s"' % E(x["say"])
            if x.get("next") is not None:
                at += ' data-next="%d"' % x["next"]
            if x.get("grey"):
                at += ' data-grey="1"'
            bc = x.get("cls", "f5-chat-option")
            if x.get("icon"):      # 글자 대신 아이콘 버튼 (접근성용 이름은 aria-label)
                b += '<button type="button" class="%s" aria-label="%s" title="%s"%s>%s</button>' % (bc, E(x["text"]), E(x["text"]), at, x["icon"])
            else:
                b += '<button type="button" class="%s"%s>%s</button>' % (bc, at, E(x["text"], quote=False))
        ex = (' data-chat="%s"' % chat) if chat else ""
        if vanish:
            ex += ' data-vanish="1"'
        html = '<div class="bd-r bd-choice %s"%s%s>%s</div>' % (cls, s._attrs(g, d, if_), ex, b)
        if inline: return html
        s.items.append(html)

    def links(s, choices, nxt=None, g=None, blackout=False, cls="", d=500):
        """choices: [(문구, 대상, 변수설정 or None)]; nxt: 「다음 이야기」 대상"""
        out = ""
        if choices:
            row = ""
            for t, to, st in choices:
                row += ('<<link "%s" "%s">><<set %s>><</link>>' % (t, to, st)) if st else "[[%s->%s]]" % (t, to)
            out += '<div class="f5-story-next f5-choices %s">%s</div>' % (cls, row)
        if nxt:
            bo = " data-blackout" if blackout else ""
            out += '<div class="f5-story-next"%s><span class="f5-next">[[다음 이야기->%s]]</span></div>' % (bo, nxt)
        if g is None:
            s.items.append(out)
        else:
            s.items.append('<div class="bd-r bd-links"%s>%s</div>' % (s._attrs(g, d), out))

    # ── 출력 ──
    def render(s):
        body = ""
        for it in s.items:
            if isinstance(it, tuple):
                _, pid, title = it
                inner = "".join(s.phones[pid])
                body += ('<div class="f5-chat-phone"><div class="f5-chat-header"><span class="f5-chat-back">‹</span><span>%s</span><span class="f5-chat-menu">⋮</span></div>'
                         '<div id="%s" class="f5-chat-messages" aria-live="polite">%s</div>'
                         '<div class="f5-chat-bottom"><span>＋</span><span class="f5-chat-input"></span><span>☰</span></div></div>\n' % (title, pid, inner))
            else:
                body += it + "\n\n"
        dark = " bd-dark" if s.dark else ""
        code = _CODES.get(s.name)           # src/unit_codes.json (tools/unit_codes.py 가 관리) — 재생성해도 코드 태그가 유지되게
        out = ":: %s [%s] {\"position\":\"%s\",\"size\":\"100,100\"}\n" % (s.name, s.tags + (" " + code if code else ""), s.pos)
        out += s.top
        if s.prev:
            out += '<div class="f5-prev-top">[[이전 이야기->%s]]</div>\n\n' % s.prev
        out += '<div class="f5-added f5-bada%s" id="f5-bd">\n\n%s</div><<done>>%s<</done>>\n' % (dark, body, s.extra_js or "<<run setup.initBada()>>")
        return out


def paras(u, lines, **kw):
    for l in lines:
        u.p(l, **kw)


PHONE_ICON = ('<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path fill="currentColor" d="M6.62 10.79a15.05 15.05 0 006.59 6.59l2.2-2.2a1 1 0 011.02-.24c1.12.37 2.33.57 3.57.57a1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.45.57 3.57a1 1 0 01-.25 1.02l-2.2 2.2z"/></svg>')


def call_panel(u, name, sub, timer=False, extra="", swipe=False, icons=False):
    """실제 발신 화면처럼: 이름·시각, 아래 초록 통화 아이콘. swipe=True면 옆 전원 버튼/아래로 밀어 닫기(= 화면 끄기)도 선택지.
    아이콘 버튼은 call_btn()으로 화면 안에 넣는다(해당 순서에 맞게 만들어지도록 따로 호출). 반환값 = 패널 위치."""
    t = ' data-timer="1"' if timer else ""
    cls = "bd-call bd-swipe" if swipe else "bd-call"
    g = '<div class="bd-gesture" aria-hidden="true"></div>' if icons else ""
    u.raw('<div class="%s"><div class="bd-call-name">%s</div><div class="bd-call-sub"%s>%s</div>%s<!--BTNS-->%s</div>'
          % (cls, E(name), t, E(sub), extra, g))
    return len(u.items) - 1


def call_btn(u, idx, g, buttons, **o):
    u.items[idx] = u.items[idx].replace("<!--BTNS-->", u.choice(g, buttons, inline=True, **o) + "<!--BTNS-->")


def rc_machine(rows, name_hint=""):
    """영수증 프린터(기존 모듈). 기기명 칸은 비워 둔다."""
    return ('''<div id="f5-rc-stage" hidden>

<div id="f5-receipt" class="f5-rc" data-stage="processing">
  <div class="f5-rc-machine">
    <div class="f5-rc-header">
      <div class="f5-rc-status"><span class="f5-rc-icon" aria-hidden="true"></span><div role="status" aria-live="polite"><span class="f5-rc-label">주문 처리 중</span></div></div>
    </div>
    <div class="f5-rc-screen"><p style="margin:0;text-align:center;letter-spacing:.2em;font-size:13px">&nbsp;</p></div>
    <div class="f5-rc-slot" aria-hidden="true"></div>
  </div>
  <div class="f5-rc-output">
    <div class="f5-rc-feed" aria-hidden="true">
      <article class="f5-rc-paper">
        <p class="bd-blank">(　　　　　　　　)</p>
        <hr>
%s
        <hr>
        <p class="f5-rc-note">같은 파일이 있습니다.</p>
      </article>
    </div>
  </div>
</div>

<div class="f5-rc-replay-wrap"><button type="button" class="f5-inline-btn f5-rc-replay" hidden>다시 출력한다.</button></div>

</div>''' % rows)


def row(a, b, if_=None):
    at = (' data-if="%s"' % if_) if if_ else ""
    return '        <div class="f5-rc-row"%s><span>%s</span><span>%s</span></div>' % (at, E(a, quote=False), E(b, quote=False))


U = []

# ───────────────────────── 1. 눈을 감는다 ─────────────────────────
u = Unit("눈을 감는다", "F5 : 같은 파일이 있습니다.", "150,250", dark=True,
         top='<<set $b_night to "", $b_jia to "", $b_cafe to "", $b_climax to "">>\n')
u.p("눈을 감았다.")
u.p('<span class="bd-tremble">지잉… 지잉…</span>', html_=True)
paras(u, [
    "또야. 휴대폰이 또 울리기 전에 잠들고 싶었다. 어젯밤엔 제대로 자지도 못했다. 지아랑 통화 끝내고도 한참 천장만 쳐다봤다.",
    "지아는 같은 과 동기다. 과제 얘기 아니면 연락할 일도 별로 없었다.",
    "근데 사흘째 답장이 없었다. 별거 아닐 수도 있는데 자꾸 신경 쓰였다. 귀찮게시리.",
    "밤 열한 시 사십팔 분. 이 시간에 전화하면 진상인가. 한참 망설였다. 그래도 걸었다.",
    "“할 얘기 있어.”",
    "지아는 그렇게 말했다. 아침 여섯 시, 학교 정문. 뭔 얘기길래 그 시간에 보자는 건지.",
    "“내일 꼭 나와.”",
    "알겠다고 했다. 분명히.",
    "머리맡에서 휴대폰이 짧게 울렸다. 눈은 안 뜨고 손만 뻗었는데, 책상 밑에 떨어진 종이가 손끝에 걸렸다. 어젯밤에 내가 적어 둔 메모였다.",
])
u.p('<span class="bd-tremble">지잉…</span>', html_=True)
u.p("아, 진짜. 뭐부터 보지.")
u.links([("휴대폰을 확인한다.", "통화 기록", None), ("메모를 확인한다.", "접힌 종이", None)], "통화 기록")
U.append(u)

# ───────────────────────── 2. 통화 기록 ─────────────────────────
u = Unit("통화 기록", "눈을 감는다", "50,400")
u.p("오전 5시 3분.")
u.p("배터리 경고에 안 읽은 알림 몇 개가 전부였다. 지아한테 온 건 없었다. 마지막 대화는 사흘 전, 과제 얘기가 끝이었다.")
u.p("뭐야. 어젯밤에 통화했는데.")
u.p("통화 목록을 열었다.")
u.raw('''<div class="bd-log" aria-label="통화 목록 화면(금요일 칸이 비어 있다)"><div class="bd-log-in">
<h4>최근 통화</h4>
<h4>금요일</h4><div class="bd-log-empty">—</div>
<h4>목요일</h4><div class="bd-log-row bd-jia"><span>통화</span><i></i></div><div class="bd-log-row"><span>통화</span><i></i></div>
<h4>수요일</h4><div class="bd-log-row"><span>통화</span><i></i></div><div class="bd-log-row"><span>통화</span><i></i></div>
</div></div>''')
paras(u, [
    "금요일 오후 11시 48분. 그 시간은 확실히 기억나는데, 목록엔 아무것도 없었다.",
    "올렸다 내렸다, 껐다 켜기까지 했다. 그대로였다. 목요일 통화는 있고 금요일 밤만 텅 비어 있었다.",
    "이상한 건 내가 아니라 휴대폰이겠지. 업데이트하고 나서 맨날 이 모양이다.",
    "지아 연락처를 눌렀다가 멈췄다. 이 새벽에 또 깨우긴 좀 미안했다.",
    "근데 이상하게 통화 끝나기 직전 말밖에 기억이 안 났다.",
    "“내일 꼭 나와.”",
    "그 앞엔 무슨 얘길 했더라.",
])
u.links([("그래도 지아한테 물어본다.", "지아의 대답", None), ("어젯밤 통화를 떠올린다.", "어젯밤의 문장", None)], "지아의 대답")
U.append(u)

# ───────────────────────── 3. 접힌 종이 ─────────────────────────
u = Unit("접힌 종이", "눈을 감는다", "250,400")
u.p("책상 밑에서 종이를 꺼냈다. 줄 공책에서 뜯은 한 장. 내 글씨였다.")
u.raw('<div class="bd-paper" role="button" tabindex="0" aria-label="접힌 종이. 누르면 뒤집힌다"><div class="a">토요일 오전 6시.<br>학교 정문.<br>늦지 말 것.</div><div class="b">“무슨 얘긴데?”</div></div>')
u.p("종이를 누르면 뒤집힌다", cls="bd-paper-hint")
paras(u, [
    "책상 위 공책에 대 보니 뜯긴 자리가 딱 맞았다.",
    "뒤집어 보니 작은 글씨가 하나 더 있었다.",
    "“무슨 얘긴데?”",
    "물어봤는데 지아는 만나서 말한다고만 했다. 나도 더 안 물었다.",
    "더 물어볼걸.",
    "메모를 주머니에 넣었다. 여섯 시까지 한 시간도 안 남았다.",
])
u.links([("어젯밤 통화를 떠올린다.", "어젯밤의 문장", None), ("지아한테 먼저 물어본다.", "지아의 대답", None)], "어젯밤의 문장")
U.append(u)

# ───────────────────────── 4. 어젯밤의 문장 ─────────────────────────
u = Unit("어젯밤의 문장", "통화 기록", "150,550")
paras(u, [
    "공책에 기억나는 대로 적기 시작했다.",
    "처음엔 내가 걸었는지 지아가 걸었는지도 헷갈렸다. 눈을 감으니까 어두운 방이랑, 손에 쥔 휴대폰이 떠올랐다.",
    "통화 버튼 위에서 손가락이 멈춰 있었다. 자고 있으면 어떡하지. 그냥 내일 할까.",
])
_cp = call_panel(u, "지아", "오후 11:48", swipe=True, icons=True)
call_btn(u, _cp, 0, [{"text": "전화를 건다", "set": "b_night=call", "cls": "bd-go", "icon": PHONE_ICON},
                     {"text": "화면 끄기", "set": "b_night=later", "cls": "bd-later", "icon": " "}],
         cls="bd-callbtns", d=200, vanish=True)
u.p("아니. 그날 나는 걸었다.", g=1, d=1400, if_="b_night=later")
u.sub("발신 중…", 1, 800)
u.sub("뚜르… 뚜르…", 1, 1300)
u.p("오후 11시 48분. 연결음이 두 번 울렸다.", g=1, d=900)
u.sub("통화 중", 1, 600)
u.p("“여보세요?”", g=1, d=1000)
u.p("지아 목소리는 작았다.", g=1)
u.p("“너 요즘 왜 답장 안 해.”", g=1)
u.p("“…좀 바빴어.”", g=1)
u.node("div", "bd-note-ring bd-center", "통화 대기", 1, 500, extra=' data-hide="1800"')
u.p("통화 중에 삐, 하고 대기음이 한 번 울렸다. 지아는 받지 않았다.", g=1, d=300)
u.p("“할 얘기 있어. 내일 아침 여섯 시, 학교 정문.”", g=1, d=1300)
u.p("“왜 그렇게 일찍?”", g=1)
u.p("잠깐 말이 끊겼다.", g=1)
u.p("“그때 아니면 못 할 것 같아서.”", g=1)
u.p("“내일 꼭 나와.”", g=1)
u.p("알겠다고 하고 끊었다.", g=1)
u.p("적고 나니까 더 또렷해졌다. 그래, 걸었다. 연결음도 들었다.", g=1, d=1100)
u.p("근데 정작 무슨 얘긴지는 안 알려 줬다.", g=1)
u.links([("지아한테 물어본다.", "지아의 대답", None)], None, g=1, d=900)
U.append(u)

# ───────────────────────── 5. 지아의 대답 (신규) ─────────────────────────
u = Unit("지아의 대답", "통화 기록", "150,700")
Unit.phones_title_name = {"bd-chat": "지아"}
u.phone("bd-chat", "지아")
u.bub("bd-chat", "me", "“어제 통화한 거 말이야. 오늘 여섯 시 맞지?”", 0, 600)
u.p("보내자마자 답장이 왔다. 이 시간에 깨어 있었나.", g=0, d=900)
u.bub("bd-chat", "jia", "“무슨 통화?”", 0, 900)
u.bub("bd-chat", "me", "“어젯밤에. 너 할 얘기 있다며.”", 0, 900)
u.bub("bd-chat", "jia", "“나 어제 너랑 전화 안 했는데?”", 0, 900)
u.p("화면을 한참 봤다. 열한 시 넘어서 분명히 통화했다. 목소리도, 대기음까지 기억나는데.", g=0, d=1100)
u.bub("bd-chat", "me", "“11시 48분. 내가 걸었잖아.”", 0, 900)
u.p("잠시 뒤 사진이 한 장 왔다. 통화 목록 캡처였다.", g=0, d=1000)
u.bub("bd-chat", "jia", "", 0, 900, raw_='<span class="bd-shot">금요일 · 오후 11:48<br>통화 시간 21분<br><i></i></span>', extra_cls=" bd-shotb")
u.p("금요일 오후 11시 48분. 통화 시간 21분. 상대 이름은 손가락으로 가려져 있었다.", g=0, d=900)
u.bub("bd-chat", "jia", "“그 시간엔 다른 사람이랑 통화했어.”", 0, 900)
u.bub("bd-chat", "me", "“누구?”", 0, 800)
u.bub("bd-chat", "jia", "“그냥 아는 사람.”", 0, 900)
u.bub("bd-chat", "jia", "“오늘은 그냥 집에 있어. 나중에 얘기하자.”", 0, 900)
u.p("지아는 까먹은 사람처럼 말하지 않았다. 오히려 무슨 말을 해야 할지 고르는 사람 같았다.", g=0, d=1100)
u.p("뭐라고 보내지.", g=0, d=900)
u.choice(0, [{"text": "추궁한다. “누군데. 이름은 왜 가려?”", "say": "누군데. 이름은 왜 가려?", "set": "b_jia=press"},
             {"text": "믿어 준다. “알겠어. 근데 무슨 일 있으면 말해.”", "say": "알겠어. 근데 무슨 일 있으면 말해.", "set": "b_jia=trust"}],
         chat="bd-chat", d=500)
# g1: 선택 뒤
u.p("숫자 1이 한참 안 사라졌다.", g=1, d=900, if_="b_jia=press")
u.bub("bd-chat", "jia", "“정 궁금하면 나와. 일곱 시, 정문 앞 카페.”", 1, 1200, if_="b_jia=press")
u.p("말투가 차가웠다. 아니, 먼저 차갑게 군 건 나였나.", g=1, d=900, if_="b_jia=press")
u.p("한참 뒤에 답장이 왔다.", g=1, d=1100, if_="b_jia=trust")
u.bub("bd-chat", "jia", "“…여섯 시 말고 일곱 시. 정문 앞 카페. 거기서 말할게.”", 1, 1000, if_="b_jia=trust")
u.p("약속이 한 시간 밀렸다. 그래도 없어진 건 아니었다.", g=1, d=900, if_="b_jia=trust")
u.links([], "남겨진 시간", g=1, d=900)
U.append(u)

# ───────────────────────── 6. 남겨진 시간 ─────────────────────────
u = Unit("남겨진 시간", "지아의 대답", "150,850")
Unit.phones_title_name = {"bd-chat": "이현"}
u.p("오전 6시 58분. 정문 앞 카페는 막 문을 연 참이었다.")
u.p("지아는 창가 자리에 먼저 와 있었다.")
u.p("지아는 나를 보고도 손을 안 흔들었다. 괜히 어제 일까지 내 탓 같았다.", if_="b_jia=press")
u.p("지아가 고개만 까딱했다. 말해 준다더니 메뉴판만 보고 있었다. 그래도 와 있었다. 그거면 됐다.", if_="b_jia=trust")
paras(u, [
    "앉자마자 메모를 꺼냈다.",
    "“봐. 여섯 시, 정문. 네가 그랬잖아.”",
    "지아는 종이를 읽고 고개를 저었다.",
    "“나 정말 그런 말 안 했어. 이건 네가 쓴 거잖아.”",
    "틀린 말은 아니었다.",
    "지아가 휴대폰을 내밀었다. 나랑 하는 대화창이었다.",
])
u.phone("bd-chat", "이현")
u.divider("bd-chat", "사흘 전 · 과제 얘기")
u.divider("bd-chat", "금요일 오후 11:51")
u.bub("bd-chat", "jia", "“늦었으니까 내일 얘기하자.”", 9, 0, extra_cls="")
u.divider("bd-chat", "오늘 새벽")
u.bub("bd-chat", "jia", "“어제 통화한 거 말이야. 오늘 여섯 시 맞지?”", 9, 0)
u.bub("bd-chat", "jia", "“11시 48분. 내가 걸었잖아.”", 9, 0)
# 위 세 말풍선은 처음부터 보이도록(정적) — 아래에서 bd-r 표시를 걷어 낸다
paras(u, [
    "내가 보낸 걸로 돼 있었다. 근데 내 휴대폰엔 없었다. 쓴 기억도 없었다.",
    "그 바로 밑에 오늘 새벽 내가 보낸 말들이 붙어 있었다. 한 사람이 쓴 것처럼.",
    "뭐야, 이거.",
])
u.p("그때 지아 휴대폰이 짧게 울렸다.", g=0, d=900)
u.raw('<div class="bd-r bd-lock"%s><div class="bd-lock-time">07:12</div><div class="bd-banner bd-r"%s data-hide="500"><b>■■</b>…지금 어디야</div></div>' % (u._attrs(0, 700), u._attrs(0, 600)))
u.p("지아가 화면을 확 엎었다. 이름은 못 봤다. 두 글자였던 것 같기도 하고.", g=0, d=1300)
u.p("지아 얼굴이 아까랑 달랐다.", g=0, d=1000)
u.p("지아는 나를 보다가 조심스럽게 물었다.", g=0, d=1000)
u.p("“근데 너 어제 공책 가지러 나간다고 하지 않았어?”", g=0, d=1000)
u.p("“무슨 공책?”", g=0, d=800)
u.p("“과제 때문에 필요한 거. 무인 출력실 간다고 했잖아.”", g=0, d=1000)
u.p("“…같이 가 볼래? 거기 분실물 모아 두는 데 있어.”", g=0, d=1000)
u.p("이상했다. 아까는 집에 있으라던 애가.", g=0, d=1000)
u.p("근데 지아가 뭘 숨기든, 지금 내 앞에 앉아 있는 건 지아였다. 할 얘기가 있다던 그 지아.", g=0, d=1100)
u.p("뭐라도 말해야 할 것 같았다.", g=0, d=900)
u.choice(0, [{"text": "그날 밤 얘기를 털어놓는다.", "set": "b_cafe=confess"},
             {"text": "숨긴다. “별거 아니야. 가자.”", "set": "b_cafe=hide"}], d=500)
for t in ["“사흘째 답장 없어서 걸었어. 열한 시 넘어서 전화하면 진상인 거 아는데. 그래도.”", "지아는 컵만 만지작거렸다.", "“…그래서 전화한 거야?”", "“응.”",
          "지아가 한참 뒤에 일어났다. “가자.” 목소리가 아까보다 작았다."]:
    u.p(t, g=1, d=1000, if_="b_cafe=confess")
for t in ["“별거 아니야. 가자.”", "지아는 대답 대신 먼저 일어났다.", "등만 보고 따라 나갔다. 할 얘기가 뭐였는지는 또 못 물었다."]:
    u.p(t, g=1, d=1000, if_="b_cafe=hide")
u.links([], "두 번째 기록", g=1, d=900)
U.append(u)

# ───────────────────────── 7. 두 번째 기록 ─────────────────────────
u = Unit("두 번째 기록", "남겨진 시간", "150,1000",
         extra_js="<<run setup.initBada()>><<run setup.initRcRoom()>>")
paras(u, [
    "무인 출력실은 학교 근처 건물 1층에 있었다.",
    "이른 시간이라 아무도 없었다. 출력기 세 대가 웅웅거리는 소리만 났다.",
    "구석에 기계가 하나 더 있었다. 이름표도 없이 “점검 중” 종이만 붙어 있었다.",
    "지아가 그쪽을 안 보려는 것 같았다. 기분 탓인가.",
    "지아가 벽에 붙은 분실물 안내문을 가리켰다. 카운터 옆 상자에 검은 공책이 하나 있었다. 표지는 내가 쓰는 거랑 똑같았고, 안쪽엔 ‘이현’이라고 적혀 있었다.",
    "내 필체였다.",
    "지난주 강의 필기, 옆에 끄적인 낙서까지 다 익숙했다. 근데 주머니 속 메모랑 대 보니 뜯긴 자리가 안 맞았다. 집에 있는 공책이랑은 다른 공책이었다.",
    "분실물 기록엔 이렇게 적혀 있었다.",
])
u.p("금요일 오후 11시 56분.<br>2번 출력기.<br>검은 공책.", html_=True)
paras(u, [
    "그 시간에 나는 집에서 메모를 쓰고 있었는데.",
    "공책 뒷장을 펼쳤다.",
    "“전화는 결국 못 했다.”",
    "급하게 쓸 때 내 글씨였다. 근데 나는 걸었다. 연결음도 들었다.",
])
u.p("공책을 지아 쪽으로 돌렸다. 지아는 그 한 줄을 오래 봤다. “…이거 네 글씨 맞아?” 대답을 못 했다.", if_="b_cafe=confess")
u.p("지아가 물었다. “뭐라고 적혀 있어?” “별거 아니야.” 거짓말하려던 건 아니었다. 그냥 뭐라고 설명할지 몰랐다.", if_="b_cafe=hide")
u.p("그때 점검 중이라던 그 기계 화면이 저절로 켜졌다. ‘출력 대기 1건’.")
u.raw('<p><button type="button" id="f5-rc-start" class="f5-inline-btn" data-glitch="1">기계 화면을 누른다.</button></p>')
rows = "\n".join([
    row("일시", "토요일 07:14"), row("이용자", "이현(1)"), "        <hr>",
    row("23:48 지아", "발신 취소 · 통화 00:00"),
    row("23:51 지아", "“늦었으니까 내일 얘기하자.”"),
    row("05:12 지아", "“알겠어. 근데 무슨 일 있으면 말해.”", "b_jia=press"),
    row("05:12 지아", "“누군데. 이름은 왜 가려?”", "b_jia=trust"),
    row("06:59 지아", "“별거 아니야. 가자.”", "b_cafe=confess"),
    row("06:59 지아", "“사흘째 답장 없어서 걸었어.”", "b_cafe=hide"),
])
after = ['<div id="f5-rc-after" hidden>\n']
for t in ["기계가 종이 한 장을 뱉어 냈다. 영수증처럼 생겼는데 금액 칸이 없었다.", "잠깐 보고만 있었다. 그래도 뜯었다.", "점검 중이라더니. 뭘 뽑았다는 건데.",
          "이용자 칸에 내 이름이 있었다. 뒤에 (1)이 붙어서.", "23시 48분, 통화 시간 00:00. 걸었다가 연결되기도 전에 끊은 기록이었다.",
          "그 밑은 더 이상했다. 새벽에 보낼까 하다 안 보낸 말. 아까 카페에서 할까 하다 안 한 말까지 찍혀 있었다.", "내가 고르지 않은 쪽을 누가 대신 고른 것처럼."]:
    after.append("<p>%s</p>\n" % E(t, quote=False))
after.append('<p>기계 위에 뭔가 붙어 있었다. 손톱만 한 나방이었다.<span class="bd-moth1" role="img" aria-label="작은 나방. 가까이 가면 날아간다"></span></p>\n')
for t in ["이 시간에, 실내에. 뭐야 진짜.", "종이를 접다가 공책 사이에 낀 걸 발견했다. 카세트테이프였다. 라벨에 손글씨로 시간이 적혀 있었다.", "23:48.",
          "카운터 옆에는 ‘분실물 확인용’이라는 쪽지가 붙은 낡은 카세트 플레이어가 있었다."]:
    after.append("<p>%s</p>\n" % E(t, quote=False))
after.append('<div class="f5-story-next f5-choices">[[테이프를 플레이어에 넣는다.->녹음된 밤]]</div>\n<div class="f5-story-next"><span class="f5-next">[[다음 이야기->녹음된 밤]]</span></div>\n</div>')
u.raw(rc_machine(rows).replace("</div>", "</div>", 1)[:-6] + "\n" + "".join(after) + "\n</div>")
U.append(u)

# ───────────────────────── 8. 녹음된 밤 ─────────────────────────
u = Unit("녹음된 밤", "두 번째 기록", "150,1075", extra_js="<<run setup.initBada()>><<run setup.initCassette()>>")
u.p("테이프를 꺼내는데 지아 휴대폰이 또 울렸다.")
u.p("“잠깐 전화 좀 받고 올게.”")
u.p("대답도 듣기 전에 지아는 문 밖으로 나갔다. 목도리는 의자에 걸어 둔 채였다. 유리문 너머로 등만 보였다. <span class=\"bd-tremble\">딸랑.</span>", html_=True)
u.p("테이프를 넣자 플레이어 안에서 릴이 천천히 돌기 시작했다.")
u.p("누가 이걸 녹음했는지는 모르겠다. 요즘 누가 테이프를 써.")
L = [
    (300, "x", "테이프를 틀자마자 익숙한 목소리 하나와, 조금 낯설지만 어디선가 들어 본 목소리가 같이 녹음기 밖으로 흘러나와 출력실에 퍼졌다.", None),
    (2300, "x", "숨소리. 한참 아무 말도 없었다.", None),
    (5000, "x2", "“이 시간에 전화하면…”", "???"),
    (7000, "x", "뚝.", None),
    (8400, "x2", "“…됐다. 늦었으니까 내일 얘기하자.”", "???"),
    (10800, "x", "치이익……", None),
    (12600, "x", "지잉. 누가 전화를 받았다.", None),
    (14400, "jia", "“너 아까 왜 걸다 끊었어.”", "???"),
    (16400, "x2", "“그냥.”", "???"),
    (18000, "jia", "“걔한테 전화 왔어.”", "???"),
    (19800, "x2", "“…뭐래.”", "???"),
    (21400, "jia", "“사흘째 왜 답장 안 하냐고.”", "???"),
    (23400, "x2", "“그래서.”", "???"),
    (25000, "jia", "“할 얘기 있다고 했어. 내일 여섯 시. 정문.”", "???"),
    (27600, "x2", "“잘했네. 그때 끝내.”", "???"),
    (29600, "jia", "“……”", "???"),
    (31400, "x2", "“왜 대답 안 해.”", "???"),
    (33800, "jia", "“……너는 끊었잖아.”", "지아"),
    (36800, "x", "치익……", None),
    (38800, "jia", "“걔는 걸더라. 이 시간에.”", "지아"),
]
lines = ""
for t, who, txt, lab in L:
    cls = "f5-cs-l" + (" f5-cs-noise" if who == "x" else "")
    lines += '  <p class="%s" data-t="%d" data-who="%s">%s%s</p>\n' % (cls, t, who, ('<small>(%s)</small>' % lab) if lab else "", E(txt, quote=False))
u.raw('''<div class="f5-cs-scene" id="f5-cs" data-end="42000">
<div class="f5-cs-deck">
  <div class="f5-cs-tape" id="f5-cs-tape">
    <div class="f5-cs-label"><span class="f5-cs-time">23:48</span><div class="f5-cs-window"><i class="f5-cs-reel" id="f5-cs-reel1"></i><i class="f5-cs-reel" id="f5-cs-reel2"></i></div></div>
  </div>
  <div class="f5-cs-btns">
    <button type="button" id="f5-cs-rew" aria-label="되감기">◀◀</button>
    <button type="button" id="f5-cs-play" aria-label="재생">▶</button>
    <button type="button" id="f5-cs-stop" aria-label="정지">■</button>
  </div>
  <p class="f5-cs-state" id="f5-cs-state">정지</p>
</div>

<div id="f5-cs-lines" class="f5-cs-lines" aria-live="polite">
%s</div>

<div id="f5-cs-after" hidden>

<p>목소리는 내 거였다. 근데 나는 저렇게 말 안 한다.</p>

<p>“할 얘기 있어. 내일 여섯 시. 정문.” 지아가 나한테 한 말이 저기서 나왔다. 저 목소리가 시킨 거였다.</p>

<p>그때 끝내. 뭘.</p>

<p>근데 이상하게 제일 오래 남은 건 마지막 말이었다.</p>

<p>걔는 걸더라.</p>

<p data-if="b_night=later">공책에 적다가 손가락이 멈칫했던 게 떠올랐다. 그 버튼을 누른 게 저쪽이었다.</p>

<p>유리문 밖을 봤다. 지아는 아직 통화 중이었다. 이쪽은 안 보고.</p>

<div class="f5-story-next f5-choices">[[공책을 놓고 간 사람을 확인한다.->받지 않은 전화]]</div>

<div class="f5-story-next"><span class="f5-next">[[다음 이야기->받지 않은 전화]]</span></div>

</div>
</div>''' % lines)
U.append(u)

# ───────────────────────── 9. 받지 않은 전화 ─────────────────────────
u = Unit("받지 않은 전화", "녹음된 밤", "150,1150")
u.p("분실물 기록 밑에 관리인 번호가 적혀 있었다. 걸었다. 야간 점검하고 아직 퇴근 전이라고 했다.")
call_panel(u, "무인 출력실 관리", "00:00", timer=True)
D = [
    "“검은 공책이요? 그 학생 거구나.”", "“공책을 놓고 간 사람을 보셨어요?”",
    "“네. 밤늦게 출력하던 학생이었어요. 공책 안 가져가느냐고 했더니 자기 거 아니라고 하던데.”",
    "공책 표지 안쪽에 적힌 이름을 봤다.", "이현.", "“몇 시쯤이었어요?”", "“열두 시 조금 전이요. 검은 옷 입고 있었어요.”",
    "관리인은 끊으려다 생각났다는 듯 덧붙였다.", "“문 앞에서 한참 휴대폰만 보고 있더라고요. 전화하려다 안 하는 사람처럼.”",
    "“어떻게 아셨어요?”", "“혼잣말을 해서요. 늦었으니까 내일 얘기하자고.”", "테이프에서 들은 그 목소리였다.",
    "“근데 학생, 오늘 새벽에도 왔었잖아요.”", "“네?”",
    "“여섯 시 조금 전에요. CCTV에 찍혔던데. 문 앞에 잠깐 있다가 정문 쪽으로 가더라고요.”", "아무 말도 못 했다.",
    "“여보세요? 학생?”", "그냥 끊었다.",
]
for i, t in enumerate(D):
    u.p(t, g=0, d=1300 if i == 0 else 1100)
u.node("div", "bd-endcall", "", 0, 500, extra=' data-endcall="1" style="display:none!important"')
for t in ["여섯 시. 정문.", "원래 내가 거기 있어야 했던 시간이었다.", "지아는 그걸 일곱 시로 바꿨다.",
          "그때 끝내. 테이프 속 목소리가 다시 떠올랐다. 뭘 끝내려고 했는지는 몰라도, 거기 서 있던 건 내가 아니었다.", "유리문 밖을 봤다.", "지아가 없었다."]:
    u.p(t, g=0, d=1500 if t.startswith("여섯") else 1100)
u.links([("지아를 찾는다.", "빈자리", None)], "빈자리", g=0, d=900)
U.append(u)

# ───────────────────────── 10. 빈자리 ─────────────────────────
u = Unit("빈자리", "받지 않은 전화", "150,1300")
u.p("문을 열고 나갔다. 딸랑.")
u.p("지아는 없었다. 건물 앞에도, 길 건너에도.")
u.p("전화를 걸었다.")
call_panel(u, "지아", "발신 중…")
u.sub("통화 중", 0, 1300)
u.p("통화 중이었다. 누구랑.", g=0, d=700)
u.p("다시 들어왔다. 의자 위에 지아 목도리가 그대로 있었다. 금방 온다는 거겠지.", g=0, d=1200)
u.p("딸랑.", g=0, d=1100)
u.p("지아인 줄 알았다.", g=0, d=1100)
u.p("검은 옷이었다.", g=0, d=1100)
u.p("얼굴을 봤다. 매일 거울에서 보는 얼굴이었다. 근데 표정이 달랐다. 입꼬리 한쪽만 올리는 거, 나는 저렇게 안 웃는다.", g=0, d=1300)
u.p("“공책은 핑계고. 너 보러 왔어. 이번엔 네가 먼저 와 있네.”", g=0, d=1300, cls="bd-x")
u.p("목소리도 내 거였다. 테이프에서 들은 그대로.", g=0, d=1200)
u.p("“…너 뭐야.”", g=0, d=1200)
u.node("div", "bd-over", "<span>“너 뭐야.”</span><span>“너 뭐야.”</span>", 0, 900)
u.p("걔가 먼저 웃었다.", g=0, d=1200)
u.p("“지아 기다려? 안 와. 내가 불렀거든.”", g=0, d=1200, cls="bd-x")
u.node("div", "bd-mothbox", "", 0, 900)
u.p("기계 위 나방이 늘어 있었다. 두 마리, 세 마리.", g=0, d=300, extra=' data-moth="3"')
u.p("걔가 내 손에 든 종이를 봤다.", g=0, d=1200, extra=' data-moth="4"')
u.p("“그거 내 거야. 이름 봐. 이현(1).”", g=0, d=1200, cls="bd-x", extra=' data-moth="5"')
u.p("“어젯밤에 고민 엄청 했어. 걸까 말까. 안 걸었지. 근데 넌 걸더라.”", g=0, d=1300, cls="bd-x", extra=' data-moth="6"')
u.p("한 발 다가왔다.", g=0, d=1100, extra=' data-moth="7"')
u.p("“그거 되게 구차하던데. 여섯 시에 나왔으면 깔끔했을 텐데.”", g=0, d=1300, cls="bd-x", extra=' data-moth="8"')
u.p("등 뒤가 출력기였다. 더 물러날 데가 없었다.", g=0, d=1200, extra=' data-moth="9"')
u.p("떠오르는 건 두 가지였다. 내가 진짜라는 걸 보여 주든가. 지아한테 전화하든가.", g=0, d=1300)
u.p("근데 받기는 할까. 아까 그렇게 굴어 놓고.", g=0, d=1100, if_="b_jia=press&b_cafe=hide")
u.p("아까 지아 목소리가 작아졌던 게 떠올랐다.", g=0, d=1100, if_="b_jia=trust|b_cafe=confess")
u.links([("증명한다. 공책이랑 메모를 꺼낸다.", "같은 종이", '$b_climax to "prove"'), ("지아에게 전화를 건다.", "다시 건 전화", '$b_climax to "redial"')], None, g=0, cls="bd-flicker", d=1000)
U.append(u)

# ───────────────────────── 11a. 다시 건 전화 (신규) ─────────────────────────
u = Unit("다시 건 전화", "빈자리", "50,1500")
u.p("휴대폰을 꺼냈다. 손이 좀 떨렸다.")
_cp = call_panel(u, "지아", "오후 11:48", icons=True)
u.raw('<div class="bd-mothbox" data-start="9" aria-hidden="true"></div>')
u.p("걔가 웃었다. “또 걸어? 이 상황에?”", g=0, d=800, cls="bd-x")
u.p("망설였다. 아까 통화 중이던데. 지금 걸면 진짜 구차한가.", g=0, d=1300)
call_btn(u, _cp, 0, [{"text": "전화를 건다", "cls": "bd-go", "icon": PHONE_ICON}], cls="bd-callbtns", d=500, vanish=True)
u.p("그래도 걸었다.", g=1, d=700)
u.sub("발신 중…", 1, 600)
u.sub("받지 않음", 1, 1800, if_="b_jia=press&b_cafe=hide")
call_btn(u, _cp, 1, [{"text": "한 번 더 건다", "cls": "bd-go", "icon": PHONE_ICON}], cls="bd-callbtns", d=500, if_="b_jia=press&b_cafe=hide", vanish=True)
u.p("한 번 더 걸었다.", g=2, d=600, if_="b_jia=press&b_cafe=hide")
u.sub("발신 중…", 2, 400, if_="b_jia=press&b_cafe=hide")
u.p('<span class="bd-tremble">뚜르… 뚜르…</span>', g=2, d=1300, html_=True)
u.sub("통화 중", 2, 700)
D = [("“…여보세요.”", ""), ("지아였다. 목소리가 작았다. 어젯밤처럼.", ""),
     ("증명할 말은 하나도 생각이 안 났다. 그래서 그냥 했다.", ""),
     ("“사흘째 답장 없어서 걸었어. 어젯밤에. 다른 이유 없어.”", ""), ("“…….”", ""),
     ("“할 얘기 있다며. 이제 해도 돼. 듣고 있을게.”", ""),
     ("수화기 너머가 조용했다. 그리고 등 뒤에서 딸랑, 소리가 났다.", ""),
     ("지아가 문 앞에 서 있었다. 휴대폰을 귀에 댄 채로.", ""), ("지아는 나 말고 걔를 봤다.", ""),
     ("“그만해.”", ""), ("“뭘.”", "bd-x"), ("“너는 끊었잖아.” 지아 목소리가 떨렸다. “얘는 걸었어. 지금도.”", ""),
     ("걔 얼굴에서 웃음이 빠졌다. 그 표정은 처음으로 나랑 똑같았다.", ""), ("“…그래.”", "bd-x")]
for t, c in D:
    u.p(t, g=2, d=1300 if t.startswith("“…여보세요") else 1150, cls=c)
u.p("걔는 공책도, 종이도 안 가져갔다. 그냥 나갔다. 딸랑.", g=2, d=1300, extra=' data-mothaway="1"')
u.p("지아랑 나만 남았다. 통화는 아직 안 끊겨 있었다. 바로 앞에 있는데 귀에서도 지아 숨소리가 들렸다.", g=2, d=1800)
u.links([], "새로운 약속", g=2, d=900)
U.append(u)

# ───────────────────────── 11b. 같은 종이 (신규) ─────────────────────────
u = Unit("같은 종이", "빈자리", "250,1500", extra_js="<<run setup.initBada()>><<run setup.initRcRoom()>>")
paras(u, ["주머니에서 메모를 꺼냈다. 가방에서 공책도.", "“봐. 내 글씨야. 어젯밤에 내가 쓴 거. 뜯긴 자리도 맞아.”", "걔는 보지도 않았다.", "“그래서?”", "“내가 진짜라고.”"])
u.p("걔가 점검 중 기계 화면을 눌렀다. “그럼 이것도 봐.”")
u.raw('<p><button type="button" id="f5-rc-start" class="f5-inline-btn" data-auto="1" data-glitch="1" hidden>기계 화면이 켜진다.</button></p>')
rows = "\n".join([row("일시", "토요일 07:31"), row("이용자", "이현"), "        <hr>",
                  row("23:48 지아", "발신 · 통화 21:04"), row("23:59 메모", "“토요일 오전 6시. 학교 정문. 늦지 말 것.”")])
after = ['<div id="f5-rc-after" hidden>\n']
for t in ["걔가 종이를 내 쪽으로 밀었다.", "“이용자 봐. 거긴 (1) 없지.”", "내가 건 전화, 내가 쓴 메모. 내 밤이었다. 근데 걔 손에서 나왔다.", "“먼저 뽑는 사람이 임자야.”", "두 장을 나란히 놨다."]:
    after.append("<p>%s</p>\n" % E(t, quote=False))
after.append('<div class="bd-papers" aria-hidden="true"><div class="bd-sheet">일시 토요일 07:14<br>이용자 이현(1)<br>23:48 발신 취소<br>통화 00:00</div><div class="bd-sheet">일시 토요일 07:31<br>이용자 이현<br>23:48 발신<br>통화 21:04</div></div>\n')
after.append('<div class="bd-pop" role="alert"><b>같은 파일이 있습니다.</b>원본을 식별할 수 없습니다.</div>\n')
for t in ["겹쳐 놓으니 글씨가 번졌다. 어느 게 내 밤인지 알아볼 수가 없었다.", "“증명은 안 돼.” 걔가 말했다. “그럼 방법은 하나지.”"]:
    after.append("<p>%s</p>\n" % E(t, quote=False))
after.append('<div class="bd-mothbox" data-start="30" aria-hidden="true"></div>\n')
for t in ["나방이 화면을 덮을 만큼 늘었다. 걔가 손을 뻗었다.", "그때 휴대폰이 울렸다. 아까 그 관리인 번호였다.", "걔가 화면 쪽을 본 사이에 뛰었다."]:
    after.append("<p>%s</p>\n" % E(t, quote=False))
after.append('<div class="f5-story-next"><span class="f5-next">[[다음 이야기->지키지 못한 약속]]</span></div>\n</div>')
u.raw(rc_machine(rows)[:-6] + "\n" + "".join(after) + "\n</div>")
U.append(u)

# ───────────────────────── 12. 새로운 약속 (끝) ─────────────────────────
u = Unit("새로운 약속", "다시 건 전화", "50,1650", tags="임바다분기 대본반영 분기끝")
Unit.phones_title_name = {"bd-chat": "지아"}
u.p("지아가 먼저 전화를 끊었다.")
u.p("“할 얘기.” 지아가 말했다. “원래 여섯 시에 하려던 거. 거기 가지 말라고 하려고 했어.”")
u.p("“…….”")
u.p("“나머지는 아직 다 못 해. 나도 정리가 안 돼서. 근데 할게. 이번엔 진짜.”")
u.p("지아는 목도리를 챙겨서 먼저 나갔다. 정리할 게 있다고 했다. 뭘 정리하는지는 안 물었다. 이번엔 안 물어도 될 것 같았다.")
u.phone("bd-chat", "지아")
u.p("지잉.", g=0, d=1200)
u.bub("bd-chat", "jia", "“오늘 오후 네 시. 정문 앞 카페.”", 0, 1000)
u.bub("bd-chat", "jia", "“이번엔 내가 먼저 가 있을게.”", 0, 1400)
u.bub("bd-chat", "me", "“ㅇㅋ. 늦지 마.”", 0, 1400, tail='<span class="bd-one bd-gone">1</span>')
u.p("1이 바로 사라졌다.", g=0, d=1200)
u.p("공책 빈 페이지에 적었다.", g=0, d=1200)
u.node("p", "bd-hand", "", 0, 500, extra=' data-type="토요일 오후 4시. 정문 앞 카페."')
u.p("그 밑에 한 줄 더 썼다.", g=0, d=800)
u.node("p", "bd-hand", "", 0, 500, extra=' data-type="“이번엔 둘 다 아는 약속.”"')
u.p("어젯밤 일은 여전히 하나도 설명이 안 됐다. 저 기계도, 테이프도, 걔도.", g=0, d=1500)
u.p("그래도 네 시엔 간다. 늦지 않게.", g=0, d=1300)
u.links([], "계속되는 알람음", g=0, blackout=True, d=900)
U.append(u)

# ───────────────────────── 13. 지키지 못한 약속 (끝) ─────────────────────────
u = Unit("지키지 못한 약속", "같은 종이", "250,1650", tags="임바다분기 대본반영 분기끝")
Unit.phones_title_name = {"bd-chat": "지아"}
u.p("얼마나 뛰었는지 모르겠다.")
u.p("정신 차려 보니 학교 정문이었다. 여섯 시에 오기로 했던 데. 걔가 기다렸다던 데.")
u.p("주머니에서 메모가 구겨져 나왔다.")
memo = "토요일 오전 6시. 학교 정문. 늦지 말 것."
u.raw('<div class="bd-memo" role="img" aria-label="%s">%s</div>' % (memo, "".join('<span style="animation-delay:%.2fs">%s</span>' % (i * 0.09, c if c != " " else "&nbsp;") for i, c in enumerate(memo))))
u.p("글씨가 번져 있었다. 땀 때문인가.")
u.phone("bd-chat", "지아")
u.bub("bd-chat", "me", "“어디야”", 0, 900)
u.bub("bd-chat", "me", "“나 정문이야”", 0, 1100, tail='<span class="bd-one">1</span>')
u.p("1이 안 사라졌다.", g=0, d=1200)
u.p("전화를 걸까 했다. 손가락이 버튼 위에서 멈췄다.", g=0, d=1300)
u.p("되게 구차하던데. 걔 말이 떠올랐다.", g=0, d=1300)
u.p("결국 안 걸었다.", g=0, d=1200)
u.p("어젯밤 걔처럼.", g=0, d=1300)
u.p("정문 앞에 서 있었다. 여섯 시는 한참 지났다.", g=0, d=1400)
u.p("그래도 나는 거기서 누군가를 기다렸다. 누굴 기다리는지는 나도 잘 몰랐다.", g=0, d=1500)
u.links([], "계속되는 알람음", g=0, blackout=True, d=1000)
U.append(u)


def main():
    t = open(TWEE, encoding="utf-8").read()
    start = t.index(":: 눈을 감는다 ")
    end = t.index(":: IF://EXIST ")
    new = "".join(x.render() + "\n" for x in U).replace("<!--BTNS-->", "")
    # 선택 뒤 보이는 정적 말풍선(남겨진 시간)은 bd-r 표시를 걷어 낸다
    new = re.sub(r'<div class="f5-chat-message friend bd-r" data-g="9" data-s="\d+" data-d="0">', '<div class="f5-chat-message friend">', new)
    open(TWEE, "w", encoding="utf-8").write(t[:start] + new + t[end:])
    print("OK:", len(U), "유닛 반영")


if __name__ == "__main__":
    main()
