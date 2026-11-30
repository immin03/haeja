"""lf03 유튜브 업로드 정보. 챕터 시간은 plan_edl_lf03.json 에서. 공개: 12/1 17:30 KST 예약(대표 11/30 "공개는 17:30에 해 매일").
저장소 루트에서: python3 scripts/side/ed_long/meta_lf03.py > /home/claude/render/lf03_meta.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf03
plan = json.load(open('scripts/side/ed_long/plan_edl_lf03.json'))
R = lf03.rows(); t0 = {}
for x in plan:
    for v in (x.get('voices') or x.get('voice') or []):
        if isinstance(v, dict): v = v.get('name') or v.get('k')
        t0.setdefault(v, x['t0'])
st = [x['t0'] for x in plan if x['type'] == 'still']
key_at = {r['k']: st[i] for i, r in enumerate(R)}
heads = [("a001", "괜찮습니다, 다 괜찮아질 겁니다"), ("마르쿠스는 이렇게 썼습니다. 앞날의 일로", "걱정은 오지 않은 일을 미리 겪는 것"),
         ("마르쿠스가 젊은 시절", "괴로움은 일이 아니라 생각에서 온다"), ("에픽테토스의 책은 이런 문장으로", "내 손에 있는 것과 없는 것"),
         ("마르쿠스는 이렇게 썼습니다. 삼천 년을", "지금 이 순간만 살아라"), ("걱정 가운데 아주 많은 것이", "남의 눈에 대한 걱정"),
         ("몸이 아플 때, 걱정은", "몸이 아플 때"), ("가장 깊은 걱정은", "사랑하는 사람을 잃을까 두려울 때"),
         ("이번에는 마르쿠스보다", "잠들기 전 하루를 정리하는 법"), ("마르쿠스는 세상을 거대한 강물에", "강물에 맡기는 마음"),
         ("오늘 밤, 이 세 가지만", "오늘 밤, 이 세 가지만")]
toc = []
for h, name in heads:
    r = next(r for r in R if r['k'] == h or r['text'].startswith(h)); toc.append((0.0 if not toc else key_at[r['k']], name))
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
desc = """괜찮습니다. 정말로, 다 괜찮아질 겁니다.
전쟁과 역병 속에서도 매일 밤 자신을 달래며 잠들었던 로마 황제 마르쿠스 아우렐리우스. 그가 걱정을 내려놓기 위해 평생 붙들었던 생각들을 들려 드립니다.
잠들기 전에 틀어 두고 편하게 들으세요.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + """

[인용]
· 마르쿠스 아우렐리우스 『명상록』 1권, 2권 5절·14절, 4권 3절·7절·18절·43절·49절, 7권 8절·64절, 8권 36절·47절, 9권 40절, 10권 3절, 12권 4절
· 에픽테토스 『엥케이리디온』 1장·5장
· 세네카 『분노에 대하여』 3권 36장

※ 영상 속 장면은 AI로 만든 이미지입니다. 몸이 아프실 때는 꼭 의료진과 상의하세요.

#명상록 #마르쿠스아우렐리우스 #걱정"""
tags = ['명상록', '마르쿠스 아우렐리우스', '걱정', '불안', '잠들기 전', '스토아 철학', '인생 조언', '마음 다스리기', '오디오북', '철학', '황제의 일기']
print(json.dumps({"title": lf03.TITLE, "description": desc, "tags": tags, "publish_at": "2026-12-01T08:30:00Z"}, ensure_ascii=False, indent=1))
