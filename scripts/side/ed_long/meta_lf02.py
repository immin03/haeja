"""lf02 유튜브 업로드 정보(제목·설명·태그). 챕터 시간은 plan_edl_lf02.json(렌더 계획)에서 읽는다.
저장소 루트에서: python3 scripts/side/ed_long/meta_lf02.py > /home/claude/render/lf02_meta.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf02
D = 'scripts/side/ed_long/'
plan = json.load(open(D + 'plan_edl_lf02.json'))
cards = [x['t0'] for x in plan if x['type'] == 'card']
close = [x['t0'] for x in plan if x['type'] == 'video'][-3]   # 맺음 첫 장면
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
toc = [(0.0 if i == 0 else t, f"{c[1]}") for i, (t, c) in enumerate(zip(cards, lf02.CH))] + [(close, "명상록은 어떤 책인가")]
desc = """로마 황제 마르쿠스 아우렐리우스가 전쟁터에서 자기 자신에게 쓴 글, 『명상록』.
누구에게 보이려고 쓴 글이 아니어서 듣기 좋은 말이 없습니다. 그 가운데 사람과 마음, 시간에 관한 냉정한 조언 17가지를 읽어 드립니다.
잠들기 전이나 일하는 동안 틀어 두고 들으셔도 좋습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + """

※ 본문은 마르쿠스 아우렐리우스 『명상록』 원전을 우리말로 옮기고 줄인 것입니다. 장마다 권·절을 화면에 적었습니다.
※ 영상 속 장면은 AI로 만든 이미지와 영상입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '냉정한 조언', '스토아 철학', '인생 조언', '인간관계', '오디오북', '철학', '잠들기 전', '명언', '황제의 일기']
print(json.dumps({"title": "무례한 사람에게 흔들리지 마라 | 마르쿠스 아우렐리우스의 냉정한 조언", "description": desc, "tags": tags}, ensure_ascii=False, indent=1))
