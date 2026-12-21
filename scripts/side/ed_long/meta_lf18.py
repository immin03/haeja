"""lf18(몸이 예전 같지 않을 때 마음을 붙잡는 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf18.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-21T08:30:00Z python3 scripts/side/ed_long/meta_lf18.py > /home/claude/up/meta_lf18.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf18
plan = json.load(open('scripts/side/ed_long/plan_edl_lf18.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf18.json'))
R = lf18.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순여섯, 엘리베이터가", "계단 세 층 앞에서")] + \
     [(p, f"{n}. {lf18.CARDS[n][0]}") for n, p in enumerate(["첫 번째.", "두 번째.", "세 번째.", "네 번째.", "다섯 번째.", "여섯 번째.", "일곱 번째."], 1)] + \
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

desc = """엘리베이터가 멈춘 날, 계단 세 층 만에 난간을 붙잡고 숨을 고르신 적이 있다면. 나이 들어 몸이 약해질 때, 몸보다 마음이 먼저 주저앉지 않게 붙잡을 일곱 가지를 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'이 삶에서 몸이 아직 버티고 있는데, 영혼이 먼저 주저앉는 것은 부끄러운 일이다.' — 새벽의 허리 통증, 밤의 증상 검색, 끼지 않는 보청기, 젊은 날의 사진, 병원 얘기뿐인 모임, 아파트 텃밭 한 평까지.
추위를 견디지 못하던 몸으로 여러 해 겨울을 전장에서 보낸 황제, 늙어 제 팔을 보며 울었던 장사 밀론, 죽는 날에도 기쁨을 먼저 적은 에피쿠로스의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 마르쿠스의 약한 몸: 카시우스 디오 『로마사』 72(71)권 6장·36장
· 크로톤의 밀론과 노인 카토의 말: 키케로 『노년에 관하여』 17·27장
· 에피쿠로스가 이도메네우스에게 쓴 마지막 편지: 디오게네스 라에르티오스 『철학자 열전』 10권 22절
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시이며, 아픈 곳은 꼭 의사와 상의하십시오.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '나이 들어 몸이 약해질 때', '노년', '건강', '아픔', '60대', '50대', '인생 조언', '스토아 철학', '에피쿠로스', '철학', '황제의 일기']
print(json.dumps({"title": lf18.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
