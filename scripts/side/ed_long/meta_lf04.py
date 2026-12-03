"""lf04(목록형 B) 유튜브 업로드 정보. 챕터 시간은 plan_edl_lf04.json 의 장면 시작 시각. 공개: 12/3 17:30 KST 예약.
저장소 루트에서: python3 scripts/side/ed_long/meta_lf04.py > /home/claude/up/meta_lf04.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf04
plan = json.load(open('scripts/side/ed_long/plan_edl_lf04.json'))
R = lf04.rows()
grp = sorted({r['g'] for r in R}); g_at = {g: plan[i + 1]['t0'] for i, g in enumerate(grp)}
assert all(plan[i + 1]['type'] in ('still', 'card') for i in range(len(grp)))
toc = [(0.0, "들어가며")]
for r in R:
    if r['kind'] == 'c':
        num = int(r['img'][1:]); toc.append((g_at[r['g']], f"{num}. {lf04.CARDS[num][0]}"))
end = next(r for r in R if r['text'].startswith("일곱 가지 사람을 이야기했습니다"))
toc.append((g_at[end['g']], "미워하지 않되, 곁에 둘 사람"))
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
desc = """나이가 들수록, 곁에 누가 있느냐가 남은 인생의 기분을 정합니다.
평생 수많은 사람에게 둘러싸여 살았던 로마 황제 마르쿠스 아우렐리우스의 『명상록』으로, 나이 들수록 곁에 두면 안 되는 사람 일곱 가지와 곁에 둘 사람을 짚어 봅니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + """

[인용]
· 마르쿠스 아우렐리우스 『명상록』 1권, 2권 1절, 3권 4절, 4권 18절, 6권 21절·48절, 7권 8절, 8권 47절·50절, 11권 15절·18절, 12권 4절
· 세네카 『도덕 서한』(루킬리우스에게 보낸 편지) 7

※ 영상 속 장면은 AI로 만든 이미지입니다.

좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다.

#명상록 #마르쿠스아우렐리우스 #인간관계"""
tags = ['명상록', '마르쿠스 아우렐리우스', '인간관계', '곁에 두면 안 되는 사람', '노후', '중년', '인생 조언', '스토아 철학', '세네카', '오디오북', '철학', '황제의 일기']
print(json.dumps({"title": lf04.TITLE, "description": desc, "tags": tags, "publish_at": "2026-12-03T08:30:00Z"}, ensure_ascii=False, indent=1))
