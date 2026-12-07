"""lf07(잠들기 전 — 고마운 사람들 1시간, E 수면) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf07.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-07T12:30:00Z python3 scripts/side/ed_long/meta_lf07.py > /home/claude/up/meta_lf07.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf07
plan = json.load(open('scripts/side/ed_long/plan_edl_lf07.json'))
R = lf07.rows()
grp = sorted({r['g'] for r in R}); g_at = {g: plan[i + 1]['t0'] for i, g in enumerate(grp)}
assert all(plan[i + 1]['type'] == 'still' for i in range(len(grp)))
CH = [("잠이 오지 않는 밤에는", "양 대신 고마운 얼굴을 센다"),
      ("내 아버지는", "얼굴도 기억 못 하는 아버지에게서"),
      ("증조할아버지에게서도", "책값만은 아끼지 않은 선택"),
      ("어릴 적, 로마의 아이들은", "편을 들지 않고, 험담을 듣지 않고"),
      ("디오그네투스라는", "열두 살의 판자 침대"),
      ("내 마음을 가장 많이", "듣기 싫은 말을 해 준 스승 루스티쿠스"),
      ("아폴로니우스라는", "고집 센 스승 아폴로니우스"),
      ("섹스투스는", "서판을 들고 학교에 간 황제"),
      ("문법을 가르치던", "부끄럽지 않게 고쳐 주는 법"),
      ("프론토는", "권력 앞에서 미리 말해 주는 사람"),
      ("카툴루스라는", "멀어진 친구를 되돌리는 마음"),
      ("세베루스에게서는", "속을 짐작하지 않아도 되는 사이"),
      ("막시무스는", "서두르지도 미루지도 않는 사람"),
      ("이렇게 나는", "왜 전쟁터에서 고마움을 적었나"),
      ("먼저, 당신을 키워 준", "당신의 고마운 이름들"),
      ("이제 몸을 한 곳씩", "몸에게 고맙다고 말하기"),
      ("나는 막사의 등불을", "이름을 세며 잠들기")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((g_at[r['g']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc)
mmss = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}" if t >= 3600 else f"{int(t // 60)}:{int(t % 60):02d}"

src = [r['src'] for r in R if r['src']]
med = sorted({s for s in src if s[0].isdigit()}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))
assert all(s[0].isdigit() or s.startswith('에픽테토스') for s in src), set(src)

desc = """잠이 오지 않는 밤, 양을 세는 대신 고마운 사람의 얼굴을 하나씩 떠올려 봅니다.
『명상록』 첫 권은 처음부터 끝까지 고맙다는 말입니다. 아버지, 가정교사, 스승 루스티쿠스·아폴로니우스·섹스투스·프론토·막시무스…
전쟁터 막사에서 황제가 한 사람씩 이름을 불러 가며 적은 글을, 한 시간 동안 아주 천천히 읽어 드립니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 에픽테토스 『엥케이리디온』 1
· 스승들의 일화: 『로마 황제 전기(Historia Augusta)』 마르쿠스 2·안토니누스 10, 필로스트라토스 『소피스트 전기』, 아풀레이우스 『변론』, 프론토 서한
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #잠들기전"""
tags = ['명상록', '마르쿠스 아우렐리우스', '잠들기 전', '잠잘 때 듣는', '수면 낭독', '1시간', '감사', '고마운 사람', '스승', '스토아 철학', '에픽테토스', '철학', '황제의 일기']
print(json.dumps({"title": lf07.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
