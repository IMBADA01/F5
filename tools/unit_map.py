#!/usr/bin/env python3
"""src/story.twee 에서 유닛별 나가는/들어오는 링크 표(UNIT_MAP.md)를 만든다. 사용: python3 tools/unit_map.py"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
t = (R/"src/story.twee").read_text(encoding="utf-8")
U = {}; order = []
for p in re.split(r"^:: ", t, flags=re.M)[1:]:
    head, _, body = p.partition("\n")
    m = re.match(r"(.*?)\s*(?:\[([^\]]*)\])?\s*(\{.*\})?\s*$", head)
    name, tags = m.group(1), (m.group(2) or "")
    if name in ("PassageHeader", "PassageFooter"): continue
    body = re.sub(r"data:[^\"')]+", "", body)
    hid = body.split("<<if false>>")[1:]
    hidtxt = "".join(hid)
    outs = []
    for lab, tg in re.findall(r"\[\[(?:([^\]]*?)->)?([^\]|]+?)\]\]", body):
        outs.append((lab or tg, tg, ("[["+tg+"]]") in hidtxt))
    U[name] = dict(tags=tags, outs=outs); order.append(name)
ins = {n: [] for n in U}
for n, u in U.items():
    for lab, tg, h in u["outs"]:
        if tg in ins and n not in ins[tg]: ins[tg].append(n)
def kind(lab, h):
    if h: return "자동/효과 이동"
    if lab.startswith("이전 이야기"): return "이전"
    if lab.startswith("다음 이야기"): return "다음"
    return "선택·본문"
def writer(tags): return "임바다" if "임바다분기" in tags else ("김민규(원본+구현)" if "원본" in tags else "김민규 대본(구현)")
EFFECT = {"6rmo7KeQ":"클릭형 카톡+암호문 소멸","이67OA":"클릭형 카톡+암전","나방 발생":"'가볍게' 블러·거울","NO ANSWER":"타자기→F5 로고(GIF 대체)→자동이동",
 "ANSWER":"선택형 카톡","오리지널":"이어폰 낙하·줍기·훑어보기","색 다른 것":"이어폰 낙하·줍기·훑어보기","OriGin@L?":"긁기+문구 도배 글리치","@nothEr?":"긁기+문구 도배 글리치",
 "연결":"선택형 카톡(0.3s/0.5s)","UnConnect":"뒤집힌 휴대폰 회전→카톡·입력중","Back Do":"타자기→로고→1초 후 일상 강제이동","archive":"비밀번호 LIMA(대문자)→자료 열람",
 "True Color?":"버튼 단계·글리치·3지선다","귀가":"눈 배경·전체 글리치·기울임·긁기","이걸로 할까":"타자 효과","패러독스":"클릭형 카톡+사진 자리","장?난":"떠다니는 문장 3초·'안돼.' 복귀","수신":"타자→소멸 반복·링크 글리치→trauma",
 "기억의 주인":"배경 회보라","차이":"진동·흔들리는 글자","기억":"기울임·떨리는 글자","F5 : 같은 파일이 있습니다.":"눈을 뜬다/눈을 감는다 좌우 분기"}
rows = ["| # | 유닛 제목 | 작성 | 패시지 ID | 들어오는 링크 | 나가는 링크 | 연출 | 구현 | 태그 |", "|---|---|---|---|---|---|---|---|---|"]
for i, n in enumerate(order, 1):
    u = U[n]
    outs = "<br>".join("%s→%s" % (kind(l, h), g) + ("" if kind(l,h) in ("이전","다음") else " 「%s」" % l[:16]) for l, g, h in u["outs"]) or "— (끝)"
    impl = "스텁" if "미완성" in u["tags"] else ("임시연결 포함" if "임시연결" in u["tags"] else "구현")
    rows.append("| %d | %s | %s | `%s` | %s | %s | %s | %s | %s |" % (i, n, writer(u["tags"]), n, ", ".join(ins[n]) or "— (진입 경로 없음)", outs, EFFECT.get(n, ""), impl, u["tags"]))
(R/"UNIT_MAP.md").write_text("# 유닛 정리표 (자동 생성: tools/unit_map.py)\n\n총 %d개 유닛 (PassageHeader/Footer 제외)\n\n" % len(order) + "\n".join(rows) + "\n", encoding="utf-8")
print(len(order), "units; 진입경로 없음:", [n for n in order if not ins[n]])
