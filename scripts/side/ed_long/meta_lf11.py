"""lf11(내가 한없이 작게 느껴질 때 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf11.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-11T08:30:00Z python3 scripts/side/ed_long/meta_lf11.py > /home/claude/up/meta_lf11.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf11
plan = json.load(open('scripts/side/ed_long/plan_edl_lf11.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf11.json'))
R = lf11.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("내가 한없이 작게 느껴지는 날", "내가 한없이 작게 느껴지는 날"),
      ("첫 번째.", "1. 작은 것은 나만이 아니다"),
      ("두 번째.", "2. 나는 부품이 아니라 몸의 한 지체다"),
      ("세 번째.", "3. 알아주는 이가 없어도 큰 사람이 있다"),
      ("네 번째.", "4. 작은 일도 그 자리에서 완성된다"),
      ("다섯 번째.", "5. 나를 작게 보는 눈부터 살펴라"),
      ("여섯 번째.", "6. 남의 길이 아니라 내 길을 보라"),
      ("일곱 번째.", "7. 작아질 때는 눈을 높이 들어라"),
      ("다시 짚어 보겠습니다.", "7가지 정리")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((k_at[r['k']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """친구는 승진했다는데 나는 제자리이고, 회의에서 한 말은 아무도 기억하지 못하는 날. 내가 한없이 작게 느껴질 때 꺼내 볼 일곱 가지입니다.
한 제국을 다스리던 사람도 '아시아도 유럽도 우주의 한 구석'이라고 적으며 작아지는 마음을 다스렸습니다.
하늘에서 땅을 내려다본 스키피오의 꿈, 메네니우스 아그리파의 '배와 팔다리' 이야기, 노예였던 에픽테토스, 작은 밭으로 돌아간 킨키나투스, 『구름』 공연에서 일어선 소크라테스, 알렉산드로스 상 앞에서 탄식한 카이사르, 하늘을 가리킨 아낙사고라스까지 — 기록에 남은 실제 이야기와 함께.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 스키피오의 꿈: 키케로 『국가론』 6권 16
· 메네니우스 아그리파의 '배와 팔다리' 이야기: 리비우스 『로마사』 2권 32
· 에픽테토스와 주인의 이야기: 오리게네스 『켈수스 반박』 7권 53
· 킨키나투스: 리비우스 『로마사』 3권 26~29
· 소크라테스와 『구름』: 아일리아노스 『잡다한 역사』 2권 13
· 카이사르와 알렉산드로스 상: 수에토니우스 『카이사르』 7
· 아낙사고라스: 디오게네스 라에르티오스 『철학자 열전』 2권 7
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '자존감', '초라함', '비교', '열등감', '인생 조언', '스토아 철학', '에픽테토스', '중년', '철학', '황제의 일기']
print(json.dumps({"title": lf11.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
