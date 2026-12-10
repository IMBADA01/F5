# F5 : 같은 파일이 있습니다. — 복원본 (2026-11-14)

## 파일 구성
| 경로 | 설명 |
|---|---|
| `F5-Twine.html` | **하나로 두 가지 용도.** 브라우저에서 바로 실행되고, Twine 2에서 가져오기(Import)도 된다. SugarCube 2.37.3 런타임 포함 |
| `index.html` | `F5-Twine.html`과 동일(GitHub Pages / itch.io 진입점). 더 이상 `parts/`를 읽지 않는다 |
| `src/story.twee` | 모든 유닛의 원고. 유닛 이름·태그·Twine 좌표 포함 |
| `src/story.css`, `src/story.js` | 원본 CSS/JS 위에 2026-11-14 추가분을 덧붙인 것(추가분은 주석으로 구분) |
| `src/story.orig.css`, `src/story.orig.js` | 잘린 원본에서 꺼낸 CSS/JS 그대로(비교용) |
| `src/assets/` | `phone.webp`, `mirror.webp`(원본 그대로), `banner-recovered.png`(무손실 복구본), `banner-recovered.webp`(HTML 삽입용) |
| `vendor/` | SugarCube 2.37.3 포맷 소스(공식 v2.37.3 소스를 직접 빌드) + 라이선스 |
| `build.py` | `python3 build.py` → `F5-Twine.html`, `index.html` 생성. 깨진 링크가 있으면 빌드가 중단된다 |
| `REPORT.md` | 분석·복구·미해결 보고 |

## 작업 방법 (두 가지 중 편한 쪽)
1. **Twine에서 편집:** Twine → 라이브러리 → 가져오기 → `F5-Twine.html`. 수정 후 "파일로 게시"한 HTML을 저장소의 `F5-Twine.html`/`index.html`에 덮어쓴다.
   (이 경우 `src/`와 어긋나므로, 이후에는 Twine 쪽을 기준으로 삼는다.)
2. **코드로 편집:** `src/story.twee` 등을 수정하고 `python3 build.py` 실행.

유닛 태그(Twine에서 색으로 보임): `원본`(초록) · `원본수정`(파랑) · `노션추가`(보라) · `재구성`(노랑, 유실 후 다시 만든 것) · `미완성`(빨강) · `보존분기`.

## 대본 문서
`docs/대본/` 에 전체 대본과 임바다 갈래 대본이 있습니다(읽기용). 자세한 내용은 `docs/대본/README.md`.
