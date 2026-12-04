"""lf05(문답 대화극 D) 유튜브 업로드 정보. 챕터 시간은 plan_edl_lf05.json 의 장면 시작 시각. 공개: 12/4 17:30 KST 예약.
저장소 루트에서: python3 scripts/side/ed_long/meta_lf05.py > /home/claude/up/meta_lf05.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf05
plan = json.load(open('scripts/side/ed_long/plan_edl_lf05.json'))
R = lf05.rows()
grp = sorted({r['g'] for r in R}); g_at = {g: plan[i + 1]['t0'] for i, g in enumerate(grp)}
assert all(plan[i + 1]['type'] in ('still', 'card') for i in range(len(grp)))
toc = [(0.0, "왜 착한 사람이 늘 손해를 볼까")]
for r in R:
    if r['kind'] == 'c':
        num = int(r['img'][1:]); toc.append((g_at[r['g']], f"질문 {num}. {lf05.CARDS[num][0]}"))
end = next(r for r in R if r['text'].startswith("황제님, 이제 조금"))
toc.append((g_at[end['g']], "착함에 울타리를 치다"))
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
desc = """평생 착하게 살았는데, 왜 늘 손해만 볼까요?
쉰다섯의 한 사람이 묻고, 이천 년 전 로마 황제 마르쿠스 아우렐리우스가 『명상록』으로 답합니다. 거절, 만만하게 보는 사람, 보상, 용서, 가족, 그리고 앞으로의 삶까지 일곱 가지 질문.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + """

[인용]
· 마르쿠스 아우렐리우스 『명상록』 1권 3절, 2권 8절, 4권 7절, 5권 6절, 6권 6절·30절, 7권 15절, 9권 20절·42절, 10권 16절, 11권 18절, 12권 4절
· 에픽테토스 『엥케이리디온』 1

※ 영상 속 장면은 AI로 만든 이미지입니다. 묻는 사람은 이야기를 위해 만든 인물입니다.

좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다.

#명상록 #마르쿠스아우렐리우스 #착한사람"""
tags = ['명상록', '마르쿠스 아우렐리우스', '착한 사람', '착한 사람 손해', '거절', '인간관계', '중년', '인생 조언', '스토아 철학', '에픽테토스', '철학', '황제의 일기']
print(json.dumps({"title": lf05.TITLE, "description": desc, "tags": tags, "publish_at": "2026-12-04T08:30:00Z"}, ensure_ascii=False, indent=1))
