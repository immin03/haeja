"""lfc(황제의 편지) 유튜브 업로드 정보. 챕터 시간은 plan_edl_lfc.json 의 장면 시작 시각. 공개: 12/2 17:30 KST 예약.
저장소 루트에서: python3 scripts/side/ed_long/meta_lfc.py > /home/claude/up/meta_lfc.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lfc
plan = json.load(open('scripts/side/ed_long/plan_edl_lfc.json'))
R = lfc.rows()
st = [x['t0'] for x in plan if x['type'] == 'still']
grp = sorted({r['g'] for r in R}); g_at = {g: st[i] for i, g in enumerate(grp)}
heads = [("이 편지를 읽는 당신은", "지친 당신에게"), ("첫째로", "아침이 무거울 때"), ("둘째로", "사람에게 상처받았을 때"),
         ("셋째로", "남의 눈이 무거울 때"), ("넷째로", "무언가를 잃었을 때"), ("다섯째로", "오늘이 하찮게 느껴질 때"),
         ("여섯째로", "내일이 두려울 때"), ("일곱째로", "스스로가 미울 때"), ("여덟째로", "혼자라고 느낄 때"),
         ("아홉째로", "다 그만두고 싶을 때"), ("편지를 마치며", "오늘 밤, 세 가지 부탁")]
toc = []
for h, name in heads:
    r = next(r for r in R if r['text'].startswith(h)); toc.append((0.0 if not toc else g_at[r['g']], name))
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
desc = """이 편지를 읽는 당신은, 아마 오늘도 많이 지쳤을 겁니다.
전쟁과 역병, 배신과 상실 속에서 매일 밤 자기 자신에게 글을 썼던 로마 황제 마르쿠스 아우렐리우스. 그 글을 지친 당신에게 보내는 편지로 엮었습니다.
잠들기 전에 틀어 두고 편하게 들으세요.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + """

[인용]
· 마르쿠스 아우렐리우스 『명상록』 1권, 2권 1절, 3권 10절, 4권 3절·7절·18절·43절·49절, 5권 1절·9절, 6권 6절·48절, 7권 8절, 8권 47절·59절, 9권 35절·42절, 10권 16절, 12권 4절

※ 영상 속 장면은 AI로 만든 이미지입니다.

좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다.

#명상록 #마르쿠스아우렐리우스 #위로"""
tags = ['명상록', '마르쿠스 아우렐리우스', '위로', '편지', '잠들기 전', '스토아 철학', '인생 조언', '마음 다스리기', '오디오북', '철학', '황제의 일기']
print(json.dumps({"title": lfc.TITLE, "description": desc, "tags": tags, "publish_at": "2026-12-02T08:30:00Z"}, ensure_ascii=False, indent=1))
