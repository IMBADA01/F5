#!/usr/bin/env python3
"""유닛 코드 관리. src/unit_codes.json(유닛명→코드)을 기준으로 story.twee 패시지 태그에 코드를 붙인다.
- 접두어: 민규 M / 바다 B / 경민 K / 현준 H / 공통·시작 화면 S (S는 SHARED 목록)
- 이미 코드가 있는 유닛은 번호를 바꾸지 않는다(삭제된 유닛 번호는 비워 둠). 새 유닛은 해당 접두어의 다음 번호를 받는다.
- 바다 갈래는 이야기 순서(story.twee 순서)대로 B01, B02 …
사용: python3 tools/unit_codes.py   (story.twee 태그 갱신 + docs/유닛_바로가기.md 생성)"""
import re, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
TW = R/"src/story.twee"; JS = R/"src/unit_codes.json"
SKIP = {"PassageHeader","PassageFooter","StoryInit","StoryData","StoryTitle"}
SHARED = ["F5 : 같은 파일이 있습니다.", "계속되는 알람음"]      # 시작 화면 / 모든 길이 돌아오는 곳
BASE = "https://imbada01.github.io/F5/"
CODE_RE = re.compile(r"^[SMBKH]\d{2,3}$")
HDR = re.compile(r"^:: (.*?)(?: \[([^\]]*)\])?(\s*\{.*\})?\s*$")

def prefix(name, tags):
    if name in SHARED: return "S"
    if "임바다분기" in tags: return "B"
    if "문현준" in tags: return "H"
    if "김경민" in tags: return "K"
    return "M"

def load_codes():
    return json.loads(JS.read_text(encoding="utf-8")) if JS.exists() else {}

def apply():
    codes = {k: v for k, v in load_codes().items() if k != "__max__"}
    parts = re.split(r"(?m)^(?=:: )", TW.read_text(encoding="utf-8"))
    units = []
    for p in parts:
        if not p.startswith(":: "): continue
        h = p.split("\n", 1)[0]; m = HDR.match(h)
        name, tags = m.group(1).strip(), (m.group(2) or "").split()
        if name in SKIP: continue
        units.append((name, [t for t in tags if not CODE_RE.match(t)]))
    names = {n for n, _ in units}
    for n in list(codes):                       # 사라진 유닛 코드는 지운다(번호는 재사용하지 않도록 max 기록)
        if n not in names: del codes[n]
    used = {}
    for n, c in codes.items(): used[c[0]] = max(used.get(c[0], 0), int(c[1:]))
    for k, v in (json.loads(JS.read_text(encoding="utf-8")).get("__max__", {}) if JS.exists() else {}).items(): used[k] = max(used.get(k, 0), v)
    units_sorted = sorted(units, key=lambda u: (SHARED.index(u[0]) if u[0] in SHARED else 99))   # S는 SHARED 순서대로(시작 화면 = S01)
    for n, tg in units_sorted:
        if n in codes: continue
        p = prefix(n, tg); used[p] = used.get(p, 0) + 1; codes[n] = "%s%02d" % (p, used[p])
    # 파일 기록(순서: 접두어 → 번호)
    out = dict(sorted(codes.items(), key=lambda kv: (kv[1][0], int(kv[1][1:]))))
    out["__max__"] = used
    JS.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # story.twee 태그 갱신
    def fix(p):
        if not p.startswith(":: "): return p
        h, _, b = p.partition("\n"); m = HDR.match(h)
        name, tags = m.group(1).strip(), [t for t in (m.group(2) or "").split() if not CODE_RE.match(t)]
        if name in SKIP: return p
        tags.append(codes[name])
        return ":: %s [%s]%s\n%s" % (name, " ".join(tags), m.group(3) or "", b)
    TW.write_text("".join(fix(p) for p in parts), encoding="utf-8")
    return codes, units

def table(codes, units):
    from urllib.parse import quote
    wr = {"S":"공통·시작","M":"김민규","B":"임바다","K":"김경민","H":"문현준"}
    rows = sorted(((codes[n], n) for n, _ in units), key=lambda x: ("SMBKH".index(x[0][0]), int(x[0][1:])))
    md = ["# 유닛 바로가기 URL 표", "", "주소 뒤에 `#u=코드`를 붙이면 그 유닛부터 시작합니다(없는 코드면 시작 화면). 기준 주소: `%s` (GitHub Pages)." % BASE, "",
          "| 코드 | 유닛명 | 작성 | 바로가기 URL |", "|---|---|---|---|"]
    for c, n in rows: md.append("| %s | %s | %s | %s#u=%s |" % (c, n.replace("|", "\\|"), wr[c[0]], BASE, c))
    return "\n".join(md) + "\n", rows

if __name__ == "__main__":
    codes, units = apply()
    md, rows = table(codes, units)
    (R/"docs/유닛_바로가기.md").write_text(md, encoding="utf-8")
    (R/"docs/유닛_바로가기.csv").write_text("코드,유닛명,바로가기 URL\n" + "".join('%s,"%s",%s#u=%s\n' % (c, n.replace('"','""'), BASE, c) for c, n in rows), encoding="utf-8-sig")
    print(len(rows), "units;", {p: sum(1 for c,_ in rows if c[0]==p) for p in "SMBKH"})
