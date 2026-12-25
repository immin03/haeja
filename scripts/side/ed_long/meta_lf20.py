"""lf20(식구끼리 자꾸 언성이 높아질 때 기억할 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf20.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-25T08:30:00Z python3 scripts/side/ed_long/meta_lf20.py > /home/claude/up/meta_lf20.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf20
plan = json.load(open('scripts/side/ed_long/plan_edl_lf20.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf20.json'))
R = lf20.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순셋, 아들과 전화로", "아들과 언성을 높인 밤")] + \
     [(p, f"{n}. {lf20.CARDS[n][0]}") for n, p in enumerate(["첫 번째.", "두 번째.", "세 번째.", "네 번째.", "다섯 번째.", "여섯 번째.", "일곱 번째."], 1)] + \
     [("일곱 가지를 다시 짚어", "7가지 정리")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((k_at[r['k']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """아들과 전화로 언성을 높이고 끊은 밤, 딸에게 해마다 같은 말을 꺼내는 명절, 사흘째 말이 없는 부부, 삼 년째 연락 없는 형제. 식구끼리 자꾸 언성이 높아질 때 덜 다투고 덜 상처 주는 일곱 가지를, 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'할 수 있거든 가르쳐 바로잡고, 그럴 수 없거든 너그러움이 바로 이럴 때 쓰라고 주어졌음을 잊지 마라.' — 늘 같은 싸움, 지키지 못하는 잔소리, 삼십 년 된 버릇, 며느리의 사양, 리모컨 냉전, 등 돌린 동생, 회사를 그만둔다는 다 큰 자식까지.
크산티페의 물벼락에 '천둥 뒤엔 비가 온다'고 웃은 소크라테스, 복수하겠다는 형제에게 '너를 다시 사랑하게 만들겠다'고 답한 에우클레이데스, 아픈 딸 곁을 떠난 아버지에게 '사랑이라면 남았어야 한다'고 한 에픽테토스의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 소크라테스와 크산티페(물벼락·도르래·거위): 디오게네스 라에르티오스 『철학자 열전』 2권 36~37장, 가죽옷 일화는 『명상록』 11권 28절
· 에우클레이데스와 형제: 플루타르코스 『모랄리아』 「형제 우애에 대하여」
· 아픈 딸을 두고 나간 아버지: 에픽테토스 『강의』 1권 11장
· 7권 41절은 황제가 옛 시인의 구절을 옮겨 적은 것입니다.
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '가족 싸움', '식구', '자식 걱정', '부부 싸움', '형제', '가족 관계', '60대', '50대', '인생 조언', '스토아 철학', '철학', '황제의 일기']
print(json.dumps({"title": lf20.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
