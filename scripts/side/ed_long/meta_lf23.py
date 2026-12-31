"""lf23(수술·이사 앞두고 망설일 때 절대 하지 마세요, B 목록 낭독 금지형 6가지) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf23.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-31T09:00:00Z python3 scripts/side/ed_long/meta_lf23.py > /home/claude/up/meta_lf23.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf23
plan = json.load(open('scripts/side/ed_long/plan_edl_lf23.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf23.json'))
R = lf23.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순넷, 무릎 수술 날짜를", "수술 날짜를 받아 놓은 밤")] + \
     [(p, f"{n}. {lf23.CARDS[n][0]}") for n, p in enumerate(["첫 번째.", "두 번째.", "세 번째.", "네 번째.", "다섯 번째.", "여섯 번째."], 1)] + \
     [("여섯 가지를 다시", "6가지 정리")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((k_at[r['k']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """무릎 수술 날짜를 받아 놓고 달력의 동그라미만 들여다보는 밤, 삼십 년 산 집을 내놓을지 망설이는 밤. 수술이든 이사든 큰일을 앞두고 망설일 때 절대 하지 말아야 할 여섯 가지와 대신 할 일을, 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'상상을 지워라. 마음의 중심을 제 손에 두어라.' — 최악의 장면을 혼자 키우는 밤, 남의 무서운 이야기, 묻지 못하고 나온 진료실, 떠나기 어려운 집, 하자와 말자 사이를 오가는 한 해, 그리고 큰일 뒤의 삶까지.
현실보다 상상 속에서 더 자주 괴로워한다는 세네카의 편지, 황제의 맥을 짚은 의사 갈레노스, 루비콘 강가에서 멈춰 선 카이사르의 이야기를 함께 담았습니다.
※ 이 영상은 마음가짐에 관한 이야기입니다. 수술 여부와 시기는 꼭 담당 의사와 상의해 정하십시오.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· '우리는 현실보다 상상 속에서 더 자주 괴로워한다': 세네카 『루킬리우스에게 보낸 도덕 서한』 13
· 황제의 배앓이와 의사 갈레노스: 갈레노스 『예후에 대하여』 11장
· 루비콘 강가의 카이사르 '주사위는 던져졌다': 수에토니우스 『황제 열전』 「율리우스 카이사르」 31~32장
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '수술 앞두고', '이사', '망설임', '결정', '불안', '무릎 수술', '노후', '60대', '50대', '인생 조언', '스토아 철학', '세네카', '황제의 일기']
print(json.dumps({"title": lf23.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
