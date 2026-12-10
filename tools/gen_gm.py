#!/usr/bin/env python3
# 경민·현준 대본(HWPX) + 김민규 5차 대본(HWP) 신규 유닛 → twee 생성 (대사는 원문 그대로)
import re, sys
SP = {"지아":"jia","도플갱어":"dop","나":"me","이현":"hyun"}
def esc(t): return t.replace("&","&amp;").replace("<","&lt;")
def img(n): return f'<div class="f5-gm-fig"><img src="{{{{IMG:gm{n}}}}}" alt=""></div>'
def miss(t): return f'<div class="f5-missing-img">[이미지 미제공] {t}</div>'
def p(t, cls=""): return f'<p{(" class=%r" % cls).replace(chr(39), chr(34)) if cls else ""}>{t}</p>'
def dl(line):
    m = re.match(r"^(지아|도플갱어|나|이현): (.*)$", line)
    if not m: return p(line)
    if m.group(1) == "도플갱어": return f'<p class="f5-dl">{m.group(2)}</p>'   # 2026-12-08 최종 대본: 도플갱어 이름표 삭제
    return f'<p class="f5-dl"><span class="f5-sp f5-sp-{SP[m.group(1)]}">{m.group(1)}:</span> {m.group(2)}</p>'
def safe(l):
    # SugarCube의 == (취소선) 해석을 막는다: 태그/링크 밖의 ==만 엔티티로
    parts = re.split(r"(<[^>]*>|\[\[.*?\]\])", l)
    return "".join(x if (i % 2) else x.replace("==", "&#61;&#61;") for i, x in enumerate(parts))
def body(lines):
    out = []
    for l in lines:
        if not l.startswith("//"): l = safe(l)
        if l.startswith("IMG:"): out.append(img(l[4:]))
        elif l.startswith("//"): out.append("/* " + l[2:].strip() + " */")
        elif l.startswith("<"): out.append(l)
        else: out.append(dl(l))
    return "\n\n".join(out)
def nav(prev, nxt, nxt_label="다음 이야기"):
    s = ""
    if prev: s += f'<div class="f5-prev-top">[[이전 이야기->{prev}]]</div>\n\n'
    return s
def tail(nxt, label="다음 이야기"):
    return f'\n\n<div class="f5-story-next"><span class="f5-next">[[{label}->{nxt}]]</span></div>' if nxt else ""
def passage(name, tags, pos, prev, content, nxt=None, wrap_cls="f5-added f5-gm", extra="", done=""):
    s = f':: {name} [{tags}] {{"position":"{pos}","size":"100,100"}}\n'
    s += nav(prev, nxt)
    s += f'<div class="{wrap_cls}"{extra}>\n\n{content}{tail(nxt)}\n\n</div>{done}\n'
    return s

TAG = "경민현준"
out = []
X = 1350
def pos(col, row): return f"{X + col*200},{100 + row*150}"

# ───────── 경민·현준 ─────────
out.append(passage("IF://EXIST", TAG, pos(0,0), "일상", body([
 "IMG:2",
 "세상에는 수많은 가짜가 존재한다. 하지만 세상에 존재하는 진짜는 없어지고 하나의 가짜만 남아있다면 그것은 가짜일까 진짜일까.",
 "일단 지아에게 조언을 구해야겠다.",
 '<div id="f5-kakao" class="f5-gm-kakao">',
 "IMG:3",
 "지아: 그래서 어떻게 할거야?", "도플갱어: 너가 먼저 접근해줘", "지아: 내가?", "도플갱어: 야 잠깐만", "지아: 7JmcPw==",
 '</div>',
 "하.. 이현이 잠에서 깨어났나 보다.",
 "이 멍청이는 무음모드도 안해놓고 잠을 자네",
 "//- 카톡 어플을 닫는다. (카톡 이미지가 꺼지는 영상 혹은 짤)",
 '<p><button type="button" class="f5-inline-btn" data-close="f5-kakao">카톡 어플을 닫는다.</button></p>',
]), "HIDdEn.exe", done="<<done>><<run setup.initGm()>><</done>>"))

out.append(passage("HIDdEn.exe", TAG, pos(0,1), "IF://EXIST", body([
 "IMG:4",
 "사람들은 가짜를 싫어하고 진짜만 인정한다. 내가 가짜인걸 들키면 모두 나를 없애려 들거야",
 "쟤만 없으면 되는거지?",
 "IMG:5",
 '<p><button type="button" class="f5-inline-btn" data-reveal="f5-hd-pick" data-hide="1">따라들어간다.</button></p>',
 '<div id="f5-hd-pick" hidden>',
 "이현이 어떤맛 과자를 고를까?",
 '<div class="f5-choice-col">[[오리지널 맛->OriGin@L]][[색다른 맛->@nother]]</div>',
 '<p class="f5-dragshow">뭘 고르든 상관없다 결국 내가 고르는 것이 진짜가 될거니까</p>',
 '</div>',
 "//(드래그 시 보일수 있도록 설정) → 위 문장은 마우스로 드래그(선택)하면 글자가 보입니다",
]), "TO:JIA", done="<<done>><<run setup.initGm()>><</done>>"))

out.append(passage("OriGin@L", "미완성 "+TAG, pos(1,1), "HIDdEn.exe",
 '<p class="f5-hint">[미완성] HIDdEn.exe의 「오리지널 맛 – OriGin@L로 이동」 도착 유닛은 경민·현준 대본에 본문이 없습니다. 김민규 유닛 「OriGin@L?」과 같은 유닛인지 팀 확인이 필요합니다.</p>'))
out.append(passage("@nother", "미완성 "+TAG, pos(1,2), "HIDdEn.exe",
 '<p class="f5-hint">[미완성] HIDdEn.exe의 「색다른 맛 – @nother로 이동」 도착 유닛은 경민·현준 대본에 본문이 없습니다. 김민규 유닛 「@nothEr?」와 같은 유닛인지 팀 확인이 필요합니다.</p>'))

out.append(passage("TO:JIA", TAG, pos(0,2), "HIDdEn.exe", body([
 "휴대폰이 진동했다.", "IMG:6", "지아: 걔는?", "나는 과자봉지를 한 손에 쥐고 답장했다",
 "도플갱어: 편의점에서 나갔어.", "지아: 언제까지 기다릴 건데?", "나는 비닐봉지를 내려다봤다.",
 "이현이 고르지 않은 과자.고작 과자 하나를 가져왔을 뿐이지만", "이제부터 시작이다", "도플갱어: 오늘 만나자.",
]), "typing…"))

out.append(passage("typing…", TAG, pos(0,3), "TO:JIA", body([
 "지아의 답장이 한참 동안 오지 않았다.", "지아: 꼭 그래야 해?", "도플갱어: 네가 먼저 접근해 준다며.",
 "지아: 그랬지. 근데 걔를 만나 보니까…", "도플갱어: 만나 봤어?", "지아: 너랑 똑같더라.",
 "나는 화면을 바라봤다. 손에 쥔 과자봉지가 구겨졌다.", "도플갱어: 그래서 걔 편이라도 들겠다는 거야?",
 '<p class="f5-typing-ind" aria-hidden="true">입력 중…</p>',
 "//(‘입력 중…’이 나타났다가 사라진다.)",
 "지아: 그런 뜻이 아니야.", "도플갱어: 그럼 오늘 만나서 얘기해.", "읽음 표시가 사라지지 않았다.",
]), "LOST//POINT"))

out.append(passage("LOST//POINT", TAG+" 임시연결", pos(0,4), "typing…", body([
 "가라앉힐 수 없는 불안감에 무적정 지아 집앞에서 기다렸다.",
 "지아: 너가 왜 여깄어?", "도플갱어: 걔가 사라져야 내가 살아. 너도 알잖아.", "지아: 걔가 사라지면 네가 진짜가 돼?",
 "도플갱어: 네가 먼저 도와주겠다며.", "지아: 그떈 걔를 몰랐어", "도플갱어: 이제와서 걔 편에 서겠다는거야?",
 "지아: 그런게 아니야.", "도플갱어: 너만큼은 내편을 들어줄거라 생각했어 정말 실망이다.",
 "난 그대로 자리를 떠났다. 무작정 돌아왔지만 머릿속은 착잡하다.",
 "//[연결] 이 유닛의 이전/다음 이야기는 대본에 적혀 있지 않아, typing…의 다음 이야기와 IF//ELSE의 이전 이야기로부터 역으로 이은 임시 연결입니다.",
]), "IF//ELSE"))

out.append(passage("IF//ELSE", TAG, pos(0,5), "LOST//POINT", body([
 "IMG:7", "지아의 말이 머릿속을 떠나지 않았다.",
 '<p class="f5-fadeline"><span class="f5-sp f5-sp-jia">지아:</span> 그땐 걔를 몰랐어.</p>',
 "//(연출: 지아의 대사가 화면 중앙에 잠시 떠 있다가 흐려짐)",
 "나를 도와주겠다고 했잖아.", "IMG:8", "어떻게 해야 하지?",
 '<div class="f5-choice-col">[[지아에게 다시 연락한다.->HOME?]][[더는 지아를 믿지 않는다.->CUT_OFF]]</div>',
]), "UNSENT"))

out.append(passage("CUT_OFF", TAG, pos(1,5), "IF//ELSE", body([
 "IMG:9", "결국 지아도 똑같았다.", "나를 이해하는 척했을 뿐이야.",
 "//(연출: 카카오톡 대화창. 지아에게 메시지를 입력한다.)",
 "도플갱어: 이제 됐어. 더는 너한테 부탁하지 않을게.",
 "//(연출: 메시지 전송. 한동안 답장이 오지 않음)",
 "지아: 잠깐만. 그런 뜻이 아니었어.",
 "//(연출: 도플갱어가 대화창을 닫는다. 알림음이 끊기고 화면이 어두워짐)",
 "이제 혼자 해결하는 수밖에 없다.", "IMG:10",
]), "TRACE.log"))

out.append(passage("TRACE.log", TAG+" 임시연결", pos(1,6), "CUT_OFF", body([
 "//(이미지: 늦은 밤, 노트북 앞에 앉아 있는 도플갱어)", "IMG:11", "어디에 있을까.",
 "//(연출: 노트북 화면에 과거 학교 단체 대화방과 공유 자료들이 열린다.)",
 "분명 걔와 관련된 기록이 남아 있을 거야.",
 "//(연출: 오래된 단체 대화방을 스크롤하다가 이현의 프로필을 발견한다.)",
 "찾았다.", "//(이미지: 프로필 정보 아래에 표시된 전화번호)", "IMG:12", "이 번호…… 아직도 쓰고 있겠지?",
 "//(연출: 번호를 휴대폰에 저장한다. 연락처 이름 입력란에 잠시 망설이다가 '이현'이라고 적는다.)",
 "이제 직접 확인해 보면 되겠네.",
 "//[연결] 다음 이야기는 OUTGOING_1의 이전 이야기(TRACE.log)로부터 역으로 이은 임시 연결입니다.",
]), "OUTGOING_1"))

out.append(passage("OUTGOING_1", TAG, pos(1,7), "TRACE.log", body([
 "//(이미지: 어두운 방. 휴대폰 연락처에 저장된 '이현'이라는 이름)", "IMG:13", "드디어 찾았네.",
 "//(연출: 연락처를 누르고 통화 버튼 위에 손가락을 올린다.)", "무슨 말을 해야 하지?", "//(잠시 망설인다.)",
 "아니, 어차피 만나야 할 사람이잖아.",
 "//(연출: 통화 버튼을 누른다. 화면에 '이현에게 전화 거는 중'이라는 문구가 나타난다.)",
 '<p class="f5-callcard">이현에게 전화 거는 중</p>',
 "//(효과: 뚜르르…… 뚜르르……)", "받아.", "//(효과: 연결음이 계속 울린다.)", "제발 받아 줘.",
 "//(연출: 연결음이 끊기고 화면이 전환된다.)",
]), "수신"))

out.append(passage("UNSENT", TAG, pos(0,6), "IF//ELSE", body([
 "//(이미지: 늦은 밤, 침대에 누워 휴대폰을 바라보는 도플갱어 이현)", "IMG:14", "연락할까.",
 "//(연출: 지아와의 대화창을 열었다가 닫는 행동 반복)", "아니, 먼저 연락할 필요는 없어.",
 "//(이미지: 읽지 않은 메시지 없이 조용한 카카오톡 대화창)", "IMG:15",
 "//(연출: 휴대폰 화면이 꺼지고 잠시 후 다시 켜짐)", "그래도 지아라면 이해해 줄 텐데.",
 "//(연출: 화면 암전)", "조금만 더 기다려 보자.",
]), "INCOMING_1"))

out.append(passage("INCOMING_1", TAG, pos(0,7), "UNSENT", body([
 "IMG:16", "//(연출: 카카오톡 알림음)",
 "지아: 아직 화났어?", "도플갱어: 아니.", "지아: 그럼 내일 만나자. 할 얘기가 있어.",
 "//(이미지: 메시지를 읽으며 잠시 고민하는 도플갱어)", "IMG:17", "먼저 연락할 생각은 없었는데.",
 "나: 알겠어.", "//(연출: 휴대폰 화면이 꺼짐)", "지아는 역시 나를 외면하지 않았다.",
]), "WATCH.exe", done="<<done>><<run setup.sfx.play('receive')>><</done>>"))

out.append(passage("HOME?", TAG, pos(-1,5), "IF//ELSE", body([
 "IMG:18", "지아의 말이 계속 머릿속을 맴돌았다.", "지아: 그땐 걔를 몰랐어.",
 "그래도 지아는 나와 같은 존재다. 나를 이해할 수 있을 거야.",
 "//(연출: 휴대폰을 꺼내 지아와의 대화창을 연다.)", "//(잠시 입력창을 바라보다 메시지를 보낸다.)",
 "도플갱어: 아까는 내가 심했어. 내일 만나서 얘기하자.", "//(연출: 메시지 전송 후 잠시 정적)",
 "지아: 그래. 내일 보자.", "//(이미지: 휴대폰을 내려놓는 도플갱어의 손)", "IMG:19",
]), "RE:QUEST"))

out.append(passage("RE:QUEST", TAG, pos(-1,6), "HOME?", body([
 "IMG:20", "지아: 걔에 대해 더 알아야겠어.", "도플갱어: 이미 충분히 알고 있잖아.",
 "지아: 네가 아는 걔 말고, 내가 직접 만난 걔.", "//(이미지: 지아의 휴대폰 화면. 본체 이현의 사진)", "IMG:21",
 "지아: 당분간 걔를 관찰해 줘. 누구를 만나고, 어디에 가는지.", "도플갱어: 그걸 알아서 뭘 하게?",
 "지아: 빈틈을 찾아야지.", "//(연출: 잠시 정적. 지아가 시선을 피한다.)", "지아: 그리고 아직은 먼저 움직이지 마.",
 "도플갱어: 알겠어.", "IMG:22", "지아는 여전히 내 편이었다.",
]), "WATCH.exe"))

out.append(passage("WATCH.exe", TAG, pos(-1,8), "RE:QUEST", body([
 "IMG:23", "지아의 부탁대로 걔를 지켜보기로 했다.", "//(이미지: 강의실에서 친구들과 웃고 있는 본체 이현)", "IMG:24",
 "별다를 것 없는 하루였다. 적어도 겉보기에는.", "//(연출: 본체 이현이 복도에서 지아를 발견하고 다가간다.)", "IMG:25",
 "그런데 왜 저렇게 웃는 거지?", "IMG:26", "//(이미지: 멀리서 두 사람을 바라보는 도플갱어의 시점. 지아의 웃는 얼굴을 확대)",
 "나와 있을 때는 본 적 없는 표정이었다.", "//(연출: 휴대폰을 꺼내 지아에게 메시지를 보낸다.)",
 "도플갱어: 지금 걔랑 같이 있어?", "//(연출: 메시지를 보낸 뒤 화면에 '읽음' 표시가 나타남. 답장은 오지 않음)",
 "무슨 얘기를 하고 있는 거야?", "IMG:27", "//(이미지: 지아와 본체 이현이 각자 다른 방향으로 걸어간다.)",
 "뭔가 잘못되고 있다.",
]), "OPEN//GAP"))

out.append(passage("OPEN//GAP", TAG, pos(-1,9), "WATCH.exe", body([
 "//(이미지: 본체 이현을 관찰하던 도플갱어. 휴대폰이 진동한다.)", "지아: 걔에 대해 알아냈어.", "도플갱어: 뭔데?", "IMG:28",
 "지아: 내일 혼자 무인 출력실에 간대. 수업 끝나고 바로.", "도플갱어: 거기서 뭘 하려고?",
 "지아: 전에 놓고 간 물건이 있나 봐. 내가 같이 가서 확인해 볼게.", "//(연출: 잠시 입력 중 표시가 나타나다 사라짐)",
 "지아: 그때 네가 들어와.", "도플갱어: 드디어 기회가 온 거네.", "지아: 이번엔 실수하지 마.", "IMG:29",
 "//(이미지: 휴대폰 화면을 바라보는 도플갱어의 얼굴)", "이제 걔를 직접 마주할 수 있다.",
 "//(연출: 화면 암전. 무인 출력실의 프린터 작동음)",
]), "CHAT://2"))

out.append(passage("CHAT://2", TAG+" 임시연결", pos(-1,10), "OPEN//GAP", body([
 "//(이미지: 침대에 누워 휴대폰을 바라보는 지아. 연락처에는 똑같은 이름을 가진 두 사람이 떠 있다.)", "IMG:30",
 "지아: 누구한테 먼저 연락해야 하지……", "//(연출: 본체 이현과 도플갱어 이현의 대화창이 번갈아 나타난다.)",
 "지아: 둘 다 이현인데.", "지아: 한쪽에는 약속을 했고, 다른 한쪽은 그냥 지나칠 수가 없어.",
 "//(연출: 메시지 입력창이 나타나고 선택지가 등장한다.)", "나는 어떤 문자를 보내야할까",
 '<div class="f5-choice-col">[[야 자냐?->CRACK.sys]][[내일 계획대로 진행하자->SYNC://2]]</div>',
 "//[연결] 이전 이야기는 OPEN//GAP의 다음 이야기로부터 역으로 이은 임시 연결입니다.",
])))

out.append(passage("CRACK.sys", TAG, pos(-2,11), "CHAT://2", body([
 "//(이미지: 어두운 방. 침대에 앉아 휴대폰을 바라보는 지아.)", "IMG:31", "//(연출: 화면에 본체 이현의 연락처가 떠 있다.)",
 "지아: 내가 왜 이렇게까지 고민하는 걸까.", "지아: 처음에는 당연히 걔를 도와야 한다고 생각했어. 나도 같은 존재였으니까.",
 "//(이미지: 과거 도플갱어와 함께했던 순간이 스쳐 지나간다.)", "IMG:32",
 "지아: 하지만 직접 만나 본 이현은 내가 알던 이현과 다르지 않았어.",
 "지아: 똑같은 얼굴, 똑같은 기억. 어쩌면 그아이도 자신이 진짜라고 믿고 있을 뿐일지도 몰라.",
 "//(연출: 지아가 휴대폰을 꼭 쥔다.)",
 '<p class="f5-dl"><span class="f5-sp f5-sp-jia">지아:</span> [[한쪽이 사라져야 한다면->BAIT.exe]]…… 정말 그게 이현이어야 할까?</p>',
 "//(잠시 침묵)", "지아: 아니. 적어도 내가 아무것도 하지 않은 채 걔가 사라지게 둘 수는 없어.",
 "//(연출: 지아가 본체 이현의 연락처를 누른다.)", "지아: 내가 내린 선택이 틀리지 않았으면 좋겠어.",
]), "UnConnect"))

out.append(passage("BAIT.exe", TAG, pos(-2,12), "CRACK.sys", body([
 "//(이미지: 늦은 오후, 무인 출력실 앞에 도착한 도플갱어)", "IMG:33", "지아는 아직 안 왔나?",
 "//(연출: 휴대폰을 확인한다. 지아에게서 온 메시지가 보인다.)", "지아: 먼저 가 있어. 조금 늦을 것 같아.",
 "도플갱어: 알겠어. 기다릴게.", "//(이미지: 텅 빈 무인 출력실. 도플갱어가 주변을 살피며 기다린다.)", "IMG:34",
 "//(시간이 흐른다. 휴대폰 화면에는 아무런 연락도 오지 않는다.)", "나: 이상하네. 벌써 이렇게 늦을 리가 없는데.",
 "//(연출: 지아에게 전화를 걸지만 연결되지 않는다.)", "나: 설마……",
 "//(이미지: 휴대폰 화면에 본체 이현과 지아가 함께 있는 사진이 떠오른다. 또는 두 사람이 만났다는 사실을 보여주는 단서가 발견된다.)", "IMG:35",
 "처음부터 나를 여기로 보내려던 거였어?", "//(잠시 침묵)", "결국 너도 걔를 선택한 거구나.",
 "//(연출: 도플갱어의 표정이 굳는다. 휴대폰을 강하게 움켜쥔다.)", "이제 누구도 믿지 않아.",
]), "CUT_OFF"))

out.append(passage("SYNC://2", TAG+" 임시연결", pos(1,11), "CHAT://2", body([
 "//(이미지: 늦은 밤, 지아의 휴대폰에 도플갱어의 답장이 도착한다.)", "IMG:36",
 "도플갱어: 내일이면 끝나는 거지?", "지아: 응. 이번에는 내가 확실히 도와줄게.",
 "//(연출: 다음 날, 무인 출력실. 지아와 도플갱어가 마주 서 있다.)", "도플갱어: 정말 괜찮겠어?",
 "지아: 이제 와서 망설일 이유는 없잖아.", "도플갱어: 걔가 오면 어떻게 할 생각이야?",
 "지아: 네가 직접 이야기해. 걔도 결국 너와 같은 이현이니까.", "//(잠시 침묵)", "도플갱어: 만약 걔가 거부하면?",
 "지아: 그때는 네가 원하는 대로 해.", "//(이미지: 무인 출력실 문이 닫히고, 두 사람의 그림자가 나란히 드리워진다.)", "IMG:37",
 "이제 물러설 곳은 없었다.",
 "//[연결] 이전 이야기는 CHAT://2의 선택지로부터, 다음 이야기는 유닛명 변경표의 순서(공조→대면)로부터 이은 임시 연결입니다.",
]), "FACE://FACE"))

out.append(passage("FACE://FACE", TAG+" 임시연결", pos(1,12), "SYNC://2", body([
 "//(이미지: 무인 출력실. 문이 열리고 본체 이현이 안으로 들어온다.)", "IMG:38",
 "이현: 지아? 무슨 일이야? 갑자기 보자고 하더니.", "//(연출: 이현의 시선이 지아 옆에 서 있는 사람에게 향한다.)",
 '<p class="f5-dl"><span class="f5-sp f5-sp-hyun">이현:</span> <span class="f5-slowtype" data-text="……누구야?" aria-label="……누구야?"></span></p>',
 "//(한글자씩천천히 나오게)",
 "//(이미지: 도플갱어가 천천히 고개를 든다. 이현과 똑같은 얼굴이 드러난다.)", "IMG:39",
 "이현: 뭐야……?", "도플갱어: 오랜만이네. 이현.", "이현: 너…… 나잖아.", "도플갱어: 이제야 제대로 마주 보네.",
 "이현: 지아, 이게 대체 무슨 일이야?", "지아: 미안해. 하지만 네가 알아야 할 일이 있어.",
 "도플갱어: 설명할 필요 없어. 내가 직접 말해 줄게.", "//(도플갱어가 이현에게 한 걸음 다가간다.)",
 "도플갱어: 우리 둘 중 하나만 남을 수 있다면, 누가 남아야 할까?", "//(잠시 침묵. 이현은 대답하지 못한다.)",
 "//[연결] 이 유닛의 이전/다음 이야기는 대본에 적혀 있지 않아 SYNC://2 → FACE://FACE → SELECT_1 순서로 이은 임시 연결입니다.",
]), "SELECT_1", done="<<done>><<run setup.initGm()>><</done>>"))

out.append(passage("SELECT_1", TAG+" 임시연결", pos(1,13), "FACE://FACE", body([
 "//(이미지: 무인 출력실. 서로 마주 선 두 명의 이현. 지아는 조금 떨어진 곳에서 두 사람을 바라본다.)", "IMG:40",
 "이현: 지아, 너도 알고 있었던 거야?", "지아: 응…… 미안해.", "이현: 그럼 지금까지 나랑 이야기했던 지아는……",
 "도플갱어: 이제 와서 그런 걸 따져서 뭐 하게?", "이현: 너는 대체 뭘 원하는데?", "도플갱어: 간단해. 네가 사라지는 거야.",
 "이현: 내가 사라지면 네가 진짜가 되는 거라고 생각해?", "도플갱어: 적어도 네가 남아 있는 것보다는 낫겠지.",
 "//(연출: 도플갱어가 이현에게 다가간다. 이현은 뒷걸음질 친다.)", "지아: 잠깐. 정말 이 방법밖에 없는 거야?",
 "도플갱어: 이제 와서 무슨 소리야. 네가 도와주겠다고 했잖아.", "//(잠시 침묵. 지아가 고개를 숙인다.)", "지아: ……알아. 미안해.",
 "//(연출: 지아가 도플갱어의 옆으로 다가선다. 두 사람의 그림자가 이현을 향해 겹쳐진다.)", "도플갱어: 걱정하지 마. 금방 끝날 거야.",
 "//(이미지: 화면에 노이즈가 발생하고 이현의 모습이 일그러진다. 나방의 날갯짓 소리가 점점 커진다.)", "IMG:41",
 "//[연결] 대본의 이전이야기가 「SELECT_1」(자기 자신)로 적혀 있어, FACE://FACE로 이은 임시 연결입니다. 팀 확인 필요.",
]), "MERGE.exe"))

alt = "세상에는 수많은 가짜가 존재한다. 하지만 진짜가 사라지고 하나의 가짜만 남았다면, 그것은 여전히 가짜일까?"
alt_html = " ".join(f'<span class="{"f5-alt-i" if i%2 else "f5-alt-n"}">{w}</span>' for i, w in enumerate(alt.split(" ")))
out.append(passage("MERGE.exe", TAG+" 분기끝", pos(1,14), "SELECT_1", body([
 "//(이미지: 무인 출력실. 화면이 심하게 일그러지고 이현의 모습이 나방의 날갯짓과 함께 흐려진다.)", "IMG:42",
 "이현: 지아…… 잠깐만……", "도플갱어: 이제 끝내자.", "//(화면 암전. 나방이 날아가는 소리와 함께 두 사람의 목소리가 겹친다.)",
 "이현: 내가…… 먼저였잖아.", "도플갱어: 아니. 내가……", "//(소리가 끊긴다.)", "//(잠시 후, 희미한 빛과 함께 휴대폰 화면이 켜진다.)",
 "//(이미지: 바닥에 떨어진 휴대폰. 화면에는 '이현'이라는 이름이 표시되어 있다.)", "IMG:43",
 "//(연출: 누군가 휴대폰을 집어 든다. 얼굴은 보여주지 않는다.)", "나: ……끝난 건가?", "//(잠시 침묵)", "나: 이제 돌아가야겠다.",
 "//(연출: 화면이 서서히 어두워진다.)", "//(암전된 화면에 마지막 문장이 나타난다.)",
 f'<p class="f5-alt">{alt_html}</p>',
 "//(정상글씨체 기울임체로 번갈아가며) → 단어마다 번갈아 적용",
])))

# 혼란 유닛은 2026-12-10 팀 확정으로 삭제됨 
out.append(passage("Who?", "대본반영", "900,2850", "수신", body([
 "“야!”", "“…….”", "“매칭 시작됐어!”", "“아!?”",
 "어제 받은 [[전화->수신]] 탓에 집중이 잘 되지 않았다. 잠을 못 잔 탓인가. 망할 장난 전화.",
 "“어라? 너 지원 포지션한다며.”", "현준이 녀석은 어이없다는 듯, 나를 바라봤다.", "“나 지금까지 계속 탱커했던거 잊었어?”",
 "“너 저번에 나랑 [[과제 때문에 얘기한 날->기억]] 기억 안 나? 그때 같이 PC방 와서 앞으로 지원하기로 했다며.”",
 "한 적 없다. 얘랑 과제 얘기. 분명 난 지아하고만 했었다.",
 '<p>“<span class="f5-shake">현준아.</span>”</p>', "아닐거다. 아닐거야.", "“그때 나 뭐 이상한 거 있었어?”", "“이상한거?”",
 "키보드와 마우스를 정신없이 누르며 현준은 잠시 생각하다 입을 열었다.", "“아! 너가 커피 한 모금도 안 마신거? …야!?”",
]), "시선", wrap_cls="f5-added f5-gm"))

out.append(passage("시선", "대본반영", K(0,0), "Who?", body([
 "폐가 찢어질 거 같다.", "얼마나 뛴 걸까. 숨이 찬다.",
 '<p><button type="button" class="f5-inline-btn" data-reveal="f5-si-a" data-hide="1">잠시 둘러본다.</button></p>',
 '<div id="f5-si-a" hidden>', miss("길거리 이미지"),
 "참 많이도 뛰어왔네.", "“…….”", "내가 하나 더 있는게 틀림없다.", "나 대신 내 지인이랑 얘기하고, 나처럼 돌아다니는 게 또 있는거다.",
 "“도플갱어.”", "도시 괴담이 떠올랐다. 서로 똑같은 사람이 돌아다니며 서로 마주치면 죽는… 그런 도시괴담이.",
 "7KO867OA7JeQ7IScIOqzhOyGjSDsi5zshKDsnbQg64qQ6ru07KeE64ukLiDsi6vri6Qu",
 '<p class="f5-lead-link">[[주위를 둘러본다.->7Iuc7ISg]]</p>', '</div>',
 "//(누르면 아래 문장으로 전부 교체 → 유닛 7Iuc7ISg 로 이동)",
]), "또각65iQ6rCBCg==", wrap_cls="f5-added f5-gm", done="<<done>><<run setup.initGm()>><</done>>"))

out.append(passage("7Iuc7ISg", "대본반영 임시연결", K(1,0), "시선", body([
 "7Y+Q6rCAIOywouyWtOyniCDqsbAg6rCZ64ukLgoK", "CuyWvOuniOuCmCDrm7Qg6rG46rmMLiDsiKjsnbQg7LCs64ukLgo=",
 miss("붉은 눈(시선)이 잔뜩 놓인 길거리 사진 — 위 이미지 변형"),
 "7LC4IOunjuydtOuPhCDrm7DslrTsmZTrhKQuCg==", "“…….”", "64K06rCAIO2VmOuCmCDrjZQg7J6I64qU6rKMIO2LgOumvOyXhuuLpC4=",
 "64KYIOuMgOyLoCDrgrQg7KeA7J247J20656RIOyWmOq4sO2VmOqzoCwg64KY7LKY65+8IOuPjOyVhOuLpOuLiOuKlCDqsowg65iQIOyeiOuKlOqxsOuLpC4K",
 "4oCc64+E7ZSM6rCx7Ja0LuKAnQo=",
 "64+E7IucIOq0tOuLtOydtCDrlqDsmKzrnpDri6QuIOyEnOuhnCDrmJHqsJnsnYAg7IKs656M7J20IOuPjOyVhOuLpOuLiOupsCDshJzroZwg66eI7KO87LmY66m0IOyjveuKlOKApiDqt7jrn7Ag64+E7Iuc6rS064u07J20LiA=",
 '<p><button type="button" id="f5-reach" class="f5-inline-btn" data-text="싫어" data-next="또각65iQ6rCBCg==">주변에서 계속 시선이 느껴진다. 싫다.</button></p>',
 "//(누르면 화면에 ‘싫어’라는 글자가 도배되고 2초후 또각65iQ6rCBCg== 유닛으로 이동)",
 "//[연결] 대본에는 이 유닛의 이전/다음 이야기가 없고, 시선 유닛의 「주위를 둘러본다.」(문장 전부 교체)로 이어집니다. 팀 확인 필요.",
]), None, wrap_cls="f5-added f5-gm", done="<<done>><<run setup.initReach()>><</done>>"))

out.append(passage("또각65iQ6rCBCg==", "대본반영", K(0,1), "시선", body([
 miss("물이 쏟아지는 수도꼭지 이미지"), "“커헉...켈록...”", "불쾌하다불쾌하다불쾌하다",
 '<p><button type="button" id="f5-tg-up" class="f5-inline-btn">고개를 든다.</button></p>',
 '<div id="f5-tg-a" hidden>',
 '<div id="f5-tg-moth" class="f5-missing-img f5-tg-moth">[이미지 미제공] 얼굴에 나방이 도배된 이현 얼굴 이미지</div>',
 '<p id="f5-tg-thud" class="f5-shake" hidden>쿵!</p>',
 '<p><button type="button" id="f5-tg-mirror" class="f5-inline-btn" hidden>다시 거울을 본다.</button></p>',
 '</div>', '<div id="f5-tg-b" hidden>', miss("정상적인 이현 얼굴 이미지"),
 "그래. 잘못 본 거였어.", "“참 나.”", "이게 뭐하는 거람.", "또각. 또각.", "“응?”", '</div>',
 "//(1.5초 후 이미지가 빠르게 내려가면서 사라짐)",
]), "Me러", wrap_cls="f5-added f5-gm", done="<<done>><<run setup.initTtogak()>><</done>>"))

out.append(passage("Me러", "대본반영 임시연결", K(0,2), "또각65iQ6rCBCg==", body([
 "매달렸다.", "마치 밧줄에 목이 매달린 것처럼.", "목에서 느껴지는 소름끼침이 마치 나방이 목에 둘러진 것 같다.",
 '<p><button type="button" id="f5-me-btn" class="f5-inline-btn">수, 숨이…</button></p>',
 "//(누르면 1초 동안 점점 화면이 하얗게 변하다 Suc/cess?유닛으로 이동)",
 "//[연결] 대본의 이전이야기가 「Me러」(자기 자신)로 적혀 있어, 앞 유닛(또각…)으로 이은 임시 연결입니다. 팀 확인 필요.",
]), "Suc/cess?", wrap_cls="f5-added f5-gm", done="<<done>><<run setup.initMe()>><</done>>"))

out.append(passage("Suc/cess?", "대본반영", K(0,3), "Me러", body([
 "늘 거울에서 보던 이목구비.", "내 얼굴이다.", "목에 붉은 손자국이 감겨있었지만 누가 뭐라해도 나였다.",
 "정신을 잃었을 뿐, 숨은 쉬고 있었다.", "“…….”", "왜 확실히 끝내지 않을걸까.", "이제와서 멈추기라도 하고 싶었던걸까.",
 '<p class="f5-suc-wrap"><button type="button" id="f5-suc-reach" class="f5-suc-reach">손을 뻗는다.</button></p>',
 '<div id="f5-suc-after" hidden>', '<p class="f5-buzz">우웅!!!</p>', miss("전화 화면 (이미지)"),
 '<div class="f5-choice-col">[[전화를 받는다->Choice]][[하던 걸 계속한다->Nameless story]]</div>', '</div>',
 '<div id="f5-suc-msg" class="f5-center-msg" hidden>이런 선택은 타인에게 맡기지 마.</div>',
 "//이전이야기-Me러로 이동 / 다음이야기-누르면 녹색 글자로 화면 중앙에 ‘이런 선택은 타인에게 맡기지 마.’(2초)라고 나타나고 다시 해당 유닛으로 이동",
]), None, wrap_cls="f5-added f5-gm", done="<<done>><<run setup.initSuc()>><</done>>").replace(
 '\n\n</div><<done>>', '\n\n<div class="f5-story-next"><span class="f5-next"><a id="f5-suc-next" role="button" tabindex="0">다음 이야기</a></span></div>\n\n</div><<done>>'))

out.append(passage("Nameless story", "대본반영", K(-1,4), "Suc/cess?", body([
 "평범한 이야기로 끝이 나버렸네.", "애초에 기대를 할 필요도 없는 그런 이야기.",
 "공주님과 왕자님이 오래오래 행복하게 살았습니다, 말을 잘 듣던 아이는 마침내 행복해졌습니다.", "지겨워라.",
 "결국 이것도 이현의 선택이니까. [[이대로 둘까.->계속되는 알람음]]",
 "아니면... 또 다른, 혹시나 있을 만약에 [[기대볼까.->Suc/cess?]]",
]), "계속되는 알람음", wrap_cls="f5-added f5-gm"))

out.append(passage("Choice", "대본반영", K(1,4), "Suc/cess?", body([
 "살아있다.", "완전히 똑같은 목소리. 몇 번이고 들었던 그 목소리가.", "휴대폰 너머에서 들려왔다.", "또한.",
 "지금까지 내가 잘못을, 잘못이 아니라고 말해줬다.", "“…….”", "깨우자.", "깨어나면 얘기하자.",
]), "story", wrap_cls="f5-added f5-gm"))

out.append(passage("story", "대본반영", K(1,5), "Choice", body([
 "나에게 이야기를 들었다.", "나에게 이야기를 했다.", "사소하게 지나쳤던 일이 너무 크게 바뀌어있었다.",
 "지금은 크게 신경쓰지 않던 그 일이.", "그때는 크게 신경쓰지 않았던 그 일이.", "이렇게 큰 차이가 될 줄은 몰랐다.",
 "거울로 착각할 만한 걸 봤다.", "비슷하지만 서로 다른, 어느 한 시점부터 확실하게 다르다고 할 수 있는 그것을", "나라고 할 수 있을까?",
 '<p><button type="button" class="f5-inline-btn" data-reveal="f5-st-a" data-hide="1">과제의 답을 생각해본다.</button></p>',
 '<div id="f5-st-a" hidden>', miss("과제의 답을 생각하는 이미지"),
 '<p><button type="button" class="f5-inline-btn" data-reveal="f5-st-b" data-hide="1">너는 나야?</button></p>',
 '<div id="f5-st-b" hidden>', "“너는 나야?”", "동시에 던져진 말.",
 '<p><button type="button" class="f5-inline-btn" data-reveal="f5-st-c" data-hide="1">답을 말한다.</button></p>',
 '<div id="f5-st-c" hidden>', "“지금 생각해보니 둘 다 나네.”", "“왜 이걸 이제야 알았을까.”", "도플갱어니 뭐니. 사실은 그냥 나였다.",
 miss("(이미지)"), '</div>', '</div>', '</div>',
]), "같은 파일이 있습니다.", wrap_cls="f5-added f5-gm", done="<<done>><<run setup.initGm()>><</done>>"))

out.append(passage("같은 파일이 있습니다.", "대본반영", K(1,6), "story", body([
 '<div id="f5-sf-lines" class="f5-sf-lines" data-lines="아. 해결됐나?|이제 시도해볼까."></div>',
 '<div id="f5-sf-ui" class="f5-sf" hidden>'
 '<div class="f5-sf-win" id="f5-sf-left"><div class="f5-sf-title">대상 폴더</div><div class="f5-sf-body" id="f5-sf-leftbody"><span class="f5-sf-empty">비어 있음</span></div></div>'
 '<div class="f5-sf-win"><div class="f5-sf-title">원본 폴더</div><div class="f5-sf-body"><div class="f5-sf-file" id="f5-sf-file" tabindex="0" aria-label="파일 (왼쪽으로 드래그)"><span class="f5-sf-ico">▤</span><span>파일</span></div></div></div>'
 '<p class="f5-sf-hint" id="f5-sf-hint">오른쪽 파일을 왼쪽으로 드래그</p>'
 '<div id="f5-sf-dlg" class="f5-sf-dlg" hidden><div class="f5-sf-dtitle">같은 파일이 있습니다.</div>'
 '<div class="f5-sf-dbody"><span id="f5-sf-dmsg"></span><div class="f5-sf-bar" id="f5-sf-barwrap" hidden><i id="f5-sf-bar"></i></div></div>'
 '<div class="f5-sf-dbtn"><button type="button" id="f5-sf-retry" class="f5-chat-option">다시 시도</button></div></div>'
 '</div>',
 '<div id="f5-sf-after" hidden>',
 "버그는 진짜 예상이 안 가네. 에코가 간섭한 덕에 쉽게 끝난 감이 있지만.",
 "흠. [[이대로 갈까?->더블갱어]]",
 "아니면... [[다른 가능성도 구경해볼까.->Suc/cess?]]", '</div>',
 "//(참고용 이미지. 오른쪽 파일을 왼쪽으로 드래그하면 ‘같은 파일이 있습니다.’가 뜨고 다시 시도 누르면 덮어쓰기 진행중...창이 뜨고 게이지가 다 차면 덮어쓰기 완료. 가 뜸) — 폴더/파일 이름은 대본에 없어 임시로 「대상 폴더/원본 폴더/파일」 로 표기",
]), "더블갱어", wrap_cls="f5-added f5-gm", done="<<done>><<run setup.initSameFile()>><</done>>").replace(
 "\n\n<div class=\"f5-story-next\"><span class=\"f5-next\">[[다음 이야기->더블갱어]]</span></div>",
 "\n\n<div class=\"f5-story-next\"><span id=\"f5-sf-next\" class=\"f5-next\" hidden>[[다음 이야기->더블갱어]]</span></div>"))

out.append(passage("더블갱어", "대본반영 임시연결", K(1,7), "story", body([
 "나는 사라졌다.", "사라졌다고 하는게 맞나 싶기도 하다.",
 "살다보면 온갖 이상한 경험을 한다고 하지만 자기 자신이랑, 그것도 다른 기억을 가진 자신이랑 대화하게 될 줄은 몰랐다.",
 "“야. 이현. 이거 봤어?”", "지아가 옆에서 보여준 영상에는…", "그게 있었다.",
 '<p class="f5-hint">[연결 대기] (5팀 링크랑 연결) — 5팀 링크 주소가 대본에 없습니다.</p>',
 "//다음이야기 – intro 페이지 → 시작 유닛(F5 : 같은 파일이 있습니다.)으로 임시 연결",
]), "F5 : 같은 파일이 있습니다.", wrap_cls="f5-added f5-gm"))

open(sys.argv[1], "w", encoding="utf-8").write("\n".join(out))
print(len(out), "passages")
