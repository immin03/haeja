"""lf21(벽에 대고 말하는 것 같을 때 덜 지치는 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf21.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-27T08:30:00Z python3 scripts/side/ed_long/meta_lf21.py > /home/claude/up/meta_lf21.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf21
plan = json.load(open('scripts/side/ed_long/plan_edl_lf21.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf21.json'))
R = lf21.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순넷, 동창 모임에서", "벽에 대고 말한 것 같던 밤")] + \
     [(p, f"{n}. {lf21.CARDS[n][0]}") for n, p in enumerate(["첫 번째.", "두 번째.", "세 번째.", "네 번째.", "다섯 번째.", "여섯 번째.", "일곱 번째."], 1)] + \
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

desc = """동창 모임에서 한 시간을 얘기하고도 벽에 대고 말한 것 같던 밤, 무릎에 좋다는 영상만 올리는 친구, 기침에도 병원에 안 가시는 아흔 아버지, 보증을 서 달라고 조르는 오랜 친구. 아무리 설명해도 안 통하는 사람 앞에서 덜 다투고 덜 지치는 일곱 가지를, 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'남이 하는 말에 주의 깊게 귀 기울이는 버릇을 들여라. 할 수 있는 한, 말하는 사람의 마음속에 들어가 보라.' — 끝까지 듣기, 두려움 보기, 놀라지 않기, 화났을 때 미루기, 기둥 지키기, 나부터 돌아보기, 그리고 끝내 안 통할 때 놓아 주기까지.
'귀가 둘이고 입이 하나인 까닭'을 말한 제논, 화가 나 든 손을 멈춘 플라톤, 법정에서 원망을 쏟고 나가 버린 헤로데스 아티쿠스 앞에서 얼굴빛 하나 바꾸지 않은 황제의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 제논 '귀가 둘이고 입이 하나인 까닭': 디오게네스 라에르티오스 『철학자 열전』 7권 23장
· 하인에게 든 손을 멈춘 플라톤: 세네카 『화에 대하여』 3권 12장
· 시르미움 법정의 헤로데스 아티쿠스와 황제: 필로스트라토스 『소피스트 전기』 2권 1장
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '말이 안 통하는 사람', '고집 센 사람', '대화법', '인간관계', '듣는 법', '노후 인간관계', '60대', '50대', '인생 조언', '스토아 철학', '철학', '황제의 일기']
print(json.dumps({"title": lf21.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
